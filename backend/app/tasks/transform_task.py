import asyncio
import uuid
import os
from app.celery_app import celery
from app.database import SessionLocal
from app.models import Task, UserSettings, VoiceModel
from app.providers.router import provider_router
from app.config import settings
from app.tasks.create_task import _update_task, _run_async
from app.utils.storage import resolve_audio_path, expose_temp_file
from app.agent.context_protocol import build_context_protocol
from app.knowledge.rag_engine import query_knowledge
from app.prompts.style_analyzer import build_style_analysis_prompt


@celery.task(name="analyze_audio")
def analyze_audio_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=20, stage="Analyzing audio...")
        params = task.input_params
        file_path = params["file_path"]

        from app.utils.audio import normalize_audio, get_audio_duration
        normalized_path = normalize_audio(file_path)
        duration = get_audio_duration(normalized_path)

        _update_task(db, task_id, progress=50, stage="Detecting BPM and key...")

        analysis = {
            "file_path": file_path,
            "normalized_path": normalized_path,
            "duration_sec": duration,
            "bpm": None,
            "key": None,
        }

        try:
            import librosa
            y, sr = librosa.load(normalized_path, sr=44100)
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            analysis["bpm"] = round(float(tempo))

            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
            key_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
            key_idx = chroma.mean(axis=1).argmax()
            analysis["key"] = key_names[key_idx]
        except Exception:
            pass

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            input_params={**params, "analysis": analysis},
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="separate_audio")
def separate_audio_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=10, stage="Preparing separation...")
        params = task.input_params

        source_task = db.query(Task).filter(Task.id == params["source_task_id"]).first()
        if not source_task or not source_task.input_params:
            raise ValueError("Source task not found or has no analysis data")

        analysis = source_task.input_params.get("analysis", {})
        audio_path = analysis.get("normalized_path") or source_task.input_params.get("file_path")

        _update_task(db, task_id, progress=30, stage="Separating stems with Demucs...")
        separator = provider_router.get_separator()
        stems = _run_async(separator.separate(audio_path))
        public_stems = {
            "vocals": expose_temp_file(stems["vocals"], "vocals"),
            "no_vocals": expose_temp_file(stems["no_vocals"], "accomp"),
        }

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            input_params={**params, "stems": public_stems},
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="voice_convert")
def voice_convert_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=10, stage="Loading voice model...")
        params = task.input_params

        voice_model = db.query(VoiceModel).filter(
            VoiceModel.id == params["voice_model_id"]
        ).first()
        if not voice_model:
            raise ValueError("Voice model not found")

        _update_task(db, task_id, progress=30, stage="Converting voice...")
        voice_provider = provider_router.get_voice()
        output_path = _run_async(
            voice_provider.convert(
                audio_path=resolve_audio_path(params["audio_path"]),
                model_path=voice_model.file_path,
                transpose=params.get("transpose", 0),
                index_path=voice_model.index_path,
            )
        )

        output_filename = os.path.basename(output_path)
        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=output_filename,
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="restyle")
def restyle_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=20, stage="Analyzing style...")
        params = task.input_params
        user_settings = db.query(UserSettings).filter(UserSettings.id == 1).first()

        _update_task(db, task_id, progress=50, stage="Generating new accompaniment...")
        music_provider = provider_router.get_music(user_settings)
        rag_snippets = query_knowledge(
            query=f"{params['target_style']} accompaniment instrumentation groove production tips",
            n_results=4,
            genre_filter=params["target_style"],
        )
        prompt = params.get("prompt")
        if not prompt:
            system_prompt, user_message = build_style_analysis_prompt(
                genre_hint=params.get("target_style")
            )
            ctx = build_context_protocol(
                task_type="restyle",
                objective="Generate accompaniment in target style while preserving musicality",
                user_constraints={"target_style": params["target_style"]},
                rag_knowledge=rag_snippets,
            )
            context_system, context_user = ctx.to_prompt_blocks()
            style_description = None
            try:
                llm = provider_router.get_llm(user_settings)
                style_description = _run_async(
                    llm.chat(
                        f"{system_prompt}\n\n{context_system}",
                        f"{user_message}\n\n{context_user}",
                        temperature=0.4,
                    )
                )
            except Exception:
                style_description = None

            prompt = (
                style_description
                or f"Instrumental accompaniment in {params['target_style']} style, high quality"
            )
            if rag_snippets:
                prompt = f"{prompt}. Reference style notes: {'; '.join(rag_snippets[:2])[:220]}"

        with open(resolve_audio_path(params["audio_path"]), "rb") as f:
            reference_audio = f.read()

        audio_bytes = _run_async(
            music_provider.generate(prompt, duration_sec=30, reference_audio=reference_audio)
        )

        output_filename = f"restyle_{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)
        with open(output_path, "wb") as f:
            f.write(audio_bytes)

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=output_filename,
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="remix")
def remix_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=20, stage="Mixing stems...")
        params = task.input_params

        from app.utils.audio import mix_audio_files
        output_filename = f"remix_{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)

        mix_audio_files(
            [
                resolve_audio_path(params["vocals_path"]),
                resolve_audio_path(params["accompaniment_path"]),
            ],
            output_path,
            crossfade_sec=0,
        )

        _update_task(db, task_id, progress=70, stage="Mastering...")
        from app.services.mastering import master_audio
        master_audio(output_path, output_path)

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=output_filename,
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()
