import { useState, useRef, type KeyboardEvent } from "react";
import { Send, Loader2, Paperclip, X, FileText } from "lucide-react";

export interface AttachedFile {
  name: string;
  text: string;
  pages?: number;
  chars: number;
}

interface Props {
  onSend: (text: string, attachment?: AttachedFile) => void;
  disabled?: boolean;
}

const ACCEPT = ".txt,.md,.py,.js,.ts,.jsx,.tsx,.json,.yaml,.yml,.csv,.pdf,.html,.sh,.go,.rs,.java,.cpp,.c,.xml";

export default function InputBar({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");
  const [attachment, setAttachment] = useState<AttachedFile | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = () => {
    const trimmed = value.trim();
    if ((!trimmed && !attachment) || disabled) return;
    onSend(trimmed, attachment ?? undefined);
    setValue("");
    setAttachment(null);
    setUploadError(null);
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleInput = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadError(null);
    setAttachment(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch("/files/extract", { method: "POST", body: formData });
      const data = await res.json();

      if (!res.ok) throw new Error(data.detail ?? "Upload failed");

      setAttachment({ name: data.filename, text: data.text, pages: data.pages, chars: data.chars });
    } catch (err: any) {
      setUploadError(err.message ?? "Failed to read file");
    } finally {
      setUploading(false);
      // reset so same file can be re-selected
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  return (
    <div className="flex flex-col gap-2">
      {/* Attached file chip */}
      {attachment && (
        <div className="flex items-center gap-2 bg-card border border-border rounded-xl px-3 py-2 text-xs w-fit max-w-full">
          <FileText size={13} className="text-accent flex-shrink-0" />
          <span className="text-gray-300 truncate max-w-xs">{attachment.name}</span>
          <span className="text-muted flex-shrink-0">
            {attachment.pages ? `${attachment.pages} pages · ` : ""}
            {(attachment.chars / 1000).toFixed(1)}k chars
          </span>
          <button
            onClick={() => setAttachment(null)}
            className="text-muted hover:text-red-400 transition-colors flex-shrink-0"
          >
            <X size={12} />
          </button>
        </div>
      )}

      {/* Upload error */}
      {uploadError && (
        <p className="text-red-400 text-xs px-1">{uploadError}</p>
      )}

      {/* Input row */}
      <div className="relative flex items-end bg-card border border-border rounded-2xl focus-within:border-accent/60 transition-colors overflow-hidden">
        {/* Hidden file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPT}
          className="hidden"
          onChange={handleFileChange}
        />

        {/* Attach section */}
        <div className="flex items-center self-stretch px-3 border-r border-border mr-1">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={disabled || uploading}
            title="Attach file"
            className="text-muted hover:text-gray-300 transition-colors flex-shrink-0 disabled:opacity-40"
          >
            {uploading
              ? <Loader2 size={16} className="animate-spin" />
              : <Paperclip size={16} />
            }
          </button>
        </div>

        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          onInput={handleInput}
          disabled={disabled}
          placeholder={attachment ? "Ask something about the file..." : "Ask the agents anything..."}
          rows={1}
          className="flex-1 bg-transparent text-sm text-gray-200 placeholder-muted resize-none outline-none max-h-48 leading-relaxed disabled:opacity-50 py-3"
        />

        <div className="flex items-center self-stretch px-3">
          <button
            onClick={handleSubmit}
            disabled={disabled || uploading || (!value.trim() && !attachment)}
            className="w-8 h-8 rounded-xl bg-accent flex items-center justify-center flex-shrink-0 hover:bg-accent-hover transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {disabled
              ? <Loader2 size={14} className="text-white animate-spin" />
              : <Send size={14} className="text-white" />
            }
          </button>
        </div>
      </div>
    </div>
  );
}
