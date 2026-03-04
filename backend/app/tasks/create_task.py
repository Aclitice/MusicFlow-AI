import asyncio
import uuid
import os
from app.celery_app import celery
from app.database import SessionLocal
from app.models import Task, Segment, SegmentVersion, Project, UserSettings
from app.providers.router import provider_router
from app.config import settings
from app.agent.context_protocol import build_context_protocol
from app.agent.evaluator import evaluate_lyrics
from app.agent.tracing import make_trace_event, append_trace
from app.knowledge.rag_engine import query_knowledge


def _update_task(db, task_id: str, **kwargs):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task:
        for k, v in kwargs.items():
            setattr(task, k, v)
        db.commit()


@celery.task(name="generate_lyrics")
def generate_lyrics_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=10, stage="Preparing prompt...")
        params = task.input_params
        project = db.query(Project).filter(Project.id == params["project_id"]).first()
        user_settings = db.query(UserSettings).filter(UserSettings.id == 1).first()
        trace: list[dict] = []

        llm = provider_router.get_llm(user_settings)

        rag_snippets = query_knowledge(
            query=f"{project.genre} lyrics structure rhyme mood {params.get('mood', '')} {params.get('theme', '')}",
            n_results=6,
            genre_filter=project.genre,
        )
        web_grounding = _maybe_fetch_web_grounding(
            user_settings,
            query=f"{project.genre} songwriting motifs {params.get('theme', '')}",
        )
        trace = append_trace(
            trace,
            make_trace_event(
                "knowledge_retrieved",
                {
                    "rag_count": len(rag_snippets),
                    "web_count": len(web_grounding),
                    "genre": project.genre,
                },
            ),
        )
        ctx = build_context_protocol(
            task_type="generate_lyrics",
            objective="Generate structured and singable full-song lyrics",
            project={"id": project.id, "genre": project.genre, "bpm": project.bpm},
            user_constraints={
                "theme": params.get("theme"),
                "mood": params.get("mood"),
                "language": params.get("language", "zh"),
                "structure": params.get("structure"),
            },
            rag_knowledge=rag_snippets,
            web_grounding=web_grounding,
            memory={"project_status": project.status},
        )
        context_system, context_user = ctx.to_prompt_blocks()

        from app.prompts.lyrics_writer import build_lyrics_prompt
        system_prompt, user_message = build_lyrics_prompt(
            genre=project.genre,
            bpm=project.bpm,
            theme=params.get("theme", ""),
            mood=params.get("mood", ""),
            language=params.get("language", "zh"),
            structure=params.get("structure"),
            context_user_block=context_user,
            context_system_block=context_system,
            rag_snippets=rag_snippets,
        )

        _update_task(db, task_id, progress=30, stage="Generating lyrics...")
        try:
            response = (
                asyncio.get_event_loop().run_until_complete(llm.chat(system_prompt, user_message))
                if not asyncio.get_event_loop().is_running()
                else _run_async(llm.chat(system_prompt, user_message))
            )
            llm_fallback_used = False
        except Exception:
            # Keep workflow usable even when external LLM is unavailable.
            response = _fallback_lyrics(params.get("theme", ""), params.get("mood", ""))
            llm_fallback_used = True
        trace = append_trace(
            trace,
            make_trace_event(
                "lyrics_generated",
                {
                    "provider": user_settings.llm_provider,
                    "fallback_used": llm_fallback_used,
                    "response_chars": len(response or ""),
                },
            ),
        )

        _update_task(db, task_id, progress=70, stage="Parsing lyrics into segments...")

        from app.prompts.lyrics_writer import parse_lyrics_segments
        segments_data = parse_lyrics_segments(response)
        lyrics_eval = evaluate_lyrics(response, params.get("structure"))
        trace = append_trace(
            trace,
            make_trace_event(
                "lyrics_evaluated",
                {"score": lyrics_eval.get("score"), "issues": lyrics_eval.get("issues", [])},
            ),
        )

        for i, seg in enumerate(segments_data):
            segment = Segment(
                project_id=project.id,
                type=seg["type"],
                order=i,
                lyrics=seg["lyrics"],
            )
            db.add(segment)

        db.commit()
        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=None,
            input_params={
                **params,
                "context_protocol": ctx.as_dict(),
                "evaluation": {"lyrics": lyrics_eval},
                "trace": trace,
            },
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="generate_segment_audio")
def generate_segment_audio(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=10, stage="Building music prompt...")
        params = task.input_params
        segment = db.query(Segment).filter(Segment.id == params["segment_id"]).first()
        project = db.query(Project).filter(Project.id == segment.project_id).first()
        user_settings = db.query(UserSettings).filter(UserSettings.id == 1).first()

        from app.prompts.music_director import build_music_prompt
        rag_snippets = query_knowledge(
            query=f"{project.genre} {segment.type} arrangement instrumentation bpm {project.bpm}",
            n_results=4,
            genre_filter=project.genre,
        )
        music_prompt = build_music_prompt(
            genre=project.genre,
            bpm=project.bpm,
            segment_type=segment.type,
            lyrics=segment.lyrics,
            prompt_override=params.get("prompt_override") or segment.prompt_override,
            provider=user_settings.music_provider,
            rag_snippets=rag_snippets,
        )

        _update_task(db, task_id, progress=30, stage="Generating audio...")
        music_provider = provider_router.get_music(user_settings)
        duration = params.get("duration_sec", 15)

        audio_bytes = _run_async(music_provider.generate(music_prompt, duration))

        output_filename = f"segment_{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)
        with open(output_path, "wb") as f:
            f.write(audio_bytes)

        _update_task(db, task_id, progress=90, stage="Saving version...")

        from app.utils.audio import get_audio_duration
        duration_sec = get_audio_duration(output_path)

        version = SegmentVersion(
            segment_id=segment.id,
            audio_path=output_filename,
            generation_params={"prompt": music_prompt, "duration_sec": duration},
            duration_sec=duration_sec,
        )
        db.add(version)

        if not segment.selected_version_id:
            db.flush()
            segment.selected_version_id = version.id

        db.commit()
        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=output_filename,
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="arrangement")
def arrangement_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=20, stage="Analyzing style...")
        params = task.input_params
        project = db.query(Project).filter(Project.id == params["project_id"]).first()
        user_settings = db.query(UserSettings).filter(UserSettings.id == 1).first()

        llm = provider_router.get_llm(user_settings)
        rag_snippets = query_knowledge(
            query=f"{params.get('genre', project.genre)} chord progression arrangement {params.get('mood', '')}",
            n_results=6,
            genre_filter=params.get("genre", project.genre),
            category_filter="chord_progressions",
        )
        ctx = build_context_protocol(
            task_type="arrangement",
            objective="Provide practical arrangement blueprint",
            project={"id": project.id, "genre": project.genre, "bpm": project.bpm, "key": project.key},
            user_constraints={"genre": params.get("genre"), "mood": params.get("mood")},
            rag_knowledge=rag_snippets,
            memory={"segments_count": len(project.segments)},
        )
        context_system, context_user = ctx.to_prompt_blocks()

        from app.prompts.arrangement_advisor import build_arrangement_prompt
        system_prompt, user_message = build_arrangement_prompt(
            genre=params.get("genre", project.genre),
            mood=params.get("mood", ""),
            bpm=project.bpm,
            key=project.key,
            context_user_block=context_user,
            context_system_block=context_system,
            rag_snippets=rag_snippets,
        )

        _update_task(db, task_id, progress=50, stage="Getting arrangement advice...")
        try:
            response = _run_async(llm.chat(system_prompt, user_message))
            fallback_used = False
        except Exception:
            response = _fallback_arrangement(params.get("genre", project.genre), params.get("mood", ""))
            fallback_used = True
        arrangement_trace = [
            make_trace_event(
                "arrangement_generated",
                {
                    "provider": user_settings.llm_provider,
                    "fallback_used": fallback_used,
                    "rag_count": len(rag_snippets),
                },
            )
        ]

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=None,
            input_params={
                **params,
                "arrangement_advice": response,
                "context_protocol": ctx.as_dict(),
                "trace": arrangement_trace,
            },
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


@celery.task(name="stitch")
def stitch_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        _update_task(db, task_id, status="processing", progress=10, stage="Collecting segments...")
        params = task.input_params
        project = db.query(Project).filter(Project.id == params["project_id"]).first()

        audio_files = []
        for segment in sorted(project.segments, key=lambda s: s.order):
            if segment.selected_version_id:
                version = db.query(SegmentVersion).filter(
                    SegmentVersion.id == segment.selected_version_id
                ).first()
                if version:
                    audio_files.append(
                        os.path.join(settings.output_dir, version.audio_path)
                    )

        if not audio_files:
            raise ValueError("No segment versions selected for stitching")

        _update_task(db, task_id, progress=40, stage="Stitching segments...")
        from app.utils.audio import mix_audio_files
        output_filename = f"final_{project.id}_{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)
        crossfade = params.get("crossfade_sec", 0.5)
        mix_audio_files(audio_files, output_path, crossfade_sec=crossfade)

        _update_task(db, task_id, progress=80, stage="Mastering...")
        from app.services.mastering import master_audio
        master_audio(output_path, output_path)

        project.status = "completed"
        db.commit()

        _update_task(
            db, task_id,
            status="completed", progress=100, stage="Done",
            result_filename=output_filename,
        )

    except Exception as e:
        _update_task(db, task_id, status="failed", error_message=str(e))
    finally:
        db.close()


def _run_async(coro):
    """Helper to run async code from sync Celery tasks."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, coro).result()
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


def _fallback_lyrics(theme: str, mood: str) -> str:
    t = theme or "new beginnings"
    m = mood or "uplifting"
    return f"""[Verse 1]
City lights are fading, morning paints the sky
I carry all my stories, but I still try
Every little heartbeat keeps a steady time
Turning broken moments into better lines

[Chorus]
We keep moving, we keep moving
Through the dark and into blue
With a fire in our voices
We become something new

[Verse 2]
Hands up to the future, let the old winds pass
Build the sound together, make this feeling last
Theme in our rhythm: {t}
Mood in every chorus: {m}

[Bridge]
If the road gets heavy, sing it anyway
Every note we’re making lights another way

[Chorus]
We keep moving, we keep moving
Through the dark and into blue
With a fire in our voices
We become something new
"""


def _fallback_arrangement(genre: str, mood: str) -> str:
    return (
        f"Fallback arrangement suggestion: style={genre or 'pop'}, mood={mood or 'neutral'}. "
        "Use intro-verse-chorus structure with dynamic build, add subtle pads in verse, "
        "strong drums and bass in chorus, and a short bridge breakdown before final chorus."
    )


def _maybe_fetch_web_grounding(user_settings: UserSettings, query: str) -> list[dict]:
    """Optionally fetch web grounding when search provider is configured."""
    try:
        provider = provider_router.get_search(user_settings)
        if not provider:
            return []
        results = _run_async(provider.search(query, num_results=3))
        return [{"title": r.title, "url": r.url, "snippet": r.snippet} for r in results]
    except Exception:
        return []
