"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";

interface Props {
  onFileSelected: (file: File) => void;
  accept?: string[];
  maxSizeMB?: number;
  label?: string;
}

export function AudioUploader({
  onFileSelected,
  accept = [".mp3", ".wav", ".flac", ".ogg"],
  maxSizeMB = 50,
  label = "Drop audio file here or click to browse",
}: Props) {
  const onDrop = useCallback(
    (files: File[]) => {
      if (files.length > 0) onFileSelected(files[0]);
    },
    [onFileSelected]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "audio/*": accept,
    },
    maxSize: maxSizeMB * 1024 * 1024,
    multiple: false,
  });

  return (
    <div
      {...getRootProps()}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 transition-colors ${
        isDragActive
          ? "border-primary bg-primary/5"
          : "border-border hover:border-primary/50 hover:bg-surface-hover"
      }`}
    >
      <input {...getInputProps()} />
      <div className="mb-2 text-3xl text-text-secondary">
        {isDragActive ? "+" : "~"}
      </div>
      <p className="text-sm text-text-secondary">{label}</p>
      <p className="mt-1 text-xs text-muted">
        {accept.join(", ")} — max {maxSizeMB}MB
      </p>
    </div>
  );
}
