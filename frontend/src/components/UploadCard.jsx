import { useRef, useState } from 'react';
import { UploadCloud, FileText, X, Loader2 } from 'lucide-react';
import { uploadFile } from '../services/api';

export default function UploadCard({ uploads, onUploadsChange }) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef(null);

  const handleFiles = async (fileList) => {
    setError('');
    setUploading(true);
    try {
      const results = [];
      for (const file of Array.from(fileList)) {
        const res = await uploadFile(file);
        results.push(res);
      }
      onUploadsChange([...uploads, ...results]);
    } catch (e) {
      setError(e.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const removeUpload = (uploadId) => {
    onUploadsChange(uploads.filter((u) => u.upload_id !== uploadId));
  };

  return (
    <div>
      <div
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          if (e.dataTransfer.files.length) handleFiles(e.dataTransfer.files);
        }}
        className={`flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed px-6 py-8 text-center cursor-pointer transition-all
          ${dragOver ? 'border-brand-cyan bg-brand-cyan/5' : 'border-white/10 hover:border-white/20 hover:bg-white/[0.02]'}`}
      >
        <div className="h-10 w-10 rounded-full grid place-items-center bg-gradient-to-br from-brand-cyan/20 to-brand-violet/20">
          {uploading ? <Loader2 size={18} className="animate-spin text-brand-cyan" /> : <UploadCloud size={18} className="text-brand-cyan" />}
        </div>
        <p className="text-sm text-slate-300">
          <span className="font-semibold text-brand-cyan">Click to upload</span> or drag and drop
        </p>
        <p className="text-xs text-slate-500">Images, PDFs, or audio · optional</p>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".png,.jpg,.jpeg,.webp,.bmp,.pdf,.wav,.mp3,.m4a,.ogg,.webm"
          onChange={(e) => e.target.files.length && handleFiles(e.target.files)}
          disabled={uploading}
          className="hidden"
        />
      </div>

      {error && <p className="mt-3 text-sm text-status-emergency">{error}</p>}

      {uploads.length > 0 && (
        <ul className="mt-4 space-y-2">
          {uploads.map((u) => (
            <li key={u.upload_id} className="flex items-center justify-between gap-3 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3.5 py-2.5">
              <span className="flex items-center gap-2.5 min-w-0">
                <FileText size={16} className="text-slate-500 shrink-0" />
                <span className="text-sm text-slate-200 truncate">{u.filename}</span>
                <span className="text-xs text-slate-500 shrink-0">({u.category})</span>
              </span>
              <button
                type="button"
                onClick={() => removeUpload(u.upload_id)}
                className="text-slate-500 hover:text-status-emergency transition-colors shrink-0"
              >
                <X size={16} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
