import { FileSpreadsheet, Upload } from "lucide-react";
import { useCallback, useState, type ReactNode } from "react";
import { useAuth } from "../context/AuthContext";

interface Props {
  children: ReactNode;
  onUpload: (file: File) => void;
  disabled?: boolean;
}

export default function DropZone({ children, onUpload, disabled }: Props) {
  const { user } = useAuth();
  const [dragging, setDragging] = useState(false);

  const handleFile = useCallback(
    (file: File) => {
      if (!file.name.toLowerCase().endsWith(".csv")) {
        alert("Only CSV files are supported");
        return;
      }
      if (!user) {
        alert("Please sign in with Google to upload datasets");
        return;
      }
      onUpload(file);
    },
    [onUpload, user]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      if (disabled) return;
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [disabled, handleFile]
  );

  return (
    <div
      className="relative flex flex-1 flex-col overflow-hidden"
      onDragEnter={(e) => {
        e.preventDefault();
        if (!disabled) setDragging(true);
      }}
      onDragOver={(e) => e.preventDefault()}
      onDragLeave={(e) => {
        if (e.currentTarget === e.target) setDragging(false);
      }}
      onDrop={onDrop}
    >
      {children}
      {dragging && (
        <div className="pointer-events-none absolute inset-0 z-50 flex items-center justify-center bg-sage-600/10 backdrop-blur-sm">
          <div className="flex flex-col items-center gap-3 rounded-2xl border-2 border-dashed border-sage-500 bg-surface-card/90 px-12 py-10">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-sage-600/20">
              <Upload className="h-7 w-7 text-sage-400" />
            </div>
            <p className="text-lg font-semibold text-white">Drop your CSV here</p>
            <p className="flex items-center gap-1.5 text-sm text-gray-400">
              <FileSpreadsheet className="h-4 w-4" />
              Any structured CSV file
            </p>
            {!user && (
              <p className="text-xs text-amber-400">Sign in required to upload</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
