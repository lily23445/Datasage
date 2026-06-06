import { useCallback, useEffect, useState } from "react";
import {
  analyzeDataset,
  deleteDataset,
  fetchChatMessages,
  fetchChatSessions,
  fetchDataset,
  fetchDatasets,
  uploadDataset,
} from "./api/client";
import ChatPanel from "./components/ChatPanel";
import DataPreview from "./components/DataPreview";
import DropZone from "./components/DropZone";
import SessionList from "./components/SessionList";
import Sidebar from "./components/Sidebar";
import { AuthProvider, useAuth } from "./context/AuthContext";
import type { ChatMessage, DatasetInfo } from "./types";

function uid() {
  return Math.random().toString(36).slice(2, 10);
}

function AppInner() {
  const { user } = useAuth();
  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [activeDataset, setActiveDataset] = useState<DatasetInfo | null>(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [previewOpen, setPreviewOpen] = useState(true);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sessions, setSessions] = useState<import("./types").ChatSession[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);

  const loadDatasets = useCallback(async () => {
    const list = await fetchDatasets();
    setDatasets(list);
    setActiveId((prev) => prev ?? list[0]?.id ?? null);
  }, []);

  useEffect(() => {
    loadDatasets().catch(console.error);
  }, [loadDatasets, user]);

  const loadSessions = useCallback(async (datasetId: string) => {
    try {
      const list = await fetchChatSessions(datasetId);
      setSessions(list);
    } catch {
      setSessions([]);
    }
  }, []);

  useEffect(() => {
    if (!activeId) {
      setActiveDataset(null);
      setMessages([]);
      setSessionId(null);
      setSessions([]);
      return;
    }
    fetchDataset(activeId).then(setActiveDataset).catch(console.error);
    loadSessions(activeId);
    setSessionId(null);
    setMessages([]);
  }, [activeId, loadSessions]);

  const loadSessionMessages = async (sid: string) => {
    const msgs = await fetchChatMessages(sid);
    setMessages(
      msgs.map((m) => ({
        id: m.id,
        role: m.role,
        content: m.content,
        response: m.response ?? undefined,
      }))
    );
    setSessionId(sid);
  };

  const handleUpload = async (file: File) => {
    if (!user) {
      alert("Please sign in with Google to upload datasets");
      return;
    }
    setUploading(true);
    try {
      const ds = await uploadDataset(file);
      await loadDatasets();
      setActiveId(ds.id);
    } catch (err) {
      alert(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this dataset?")) return;
    await deleteDataset(id);
    const remaining = datasets.filter((d) => d.id !== id);
    setDatasets(remaining);
    if (activeId === id) setActiveId(remaining[0]?.id ?? null);
  };

  const handleSend = async (question: string) => {
    if (!activeId) return;
    const userMsg: ChatMessage = { id: uid(), role: "user", content: question };
    const loadingMsg: ChatMessage = {
      id: uid(),
      role: "assistant",
      content: "",
      loading: true,
    };
    setMessages((prev) => [...prev, userMsg, loadingMsg]);
    setLoading(true);
    try {
      const response = await analyzeDataset(activeId, question, sessionId);
      if (response.session_id) {
        setSessionId(response.session_id);
        loadSessions(activeId);
      }
      setMessages((prev) =>
        prev.map((m) =>
          m.id === loadingMsg.id
            ? { ...m, loading: false, response, content: response.answer }
            : m
        )
      );
    } catch {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === loadingMsg.id
            ? {
                ...m,
                loading: false,
                content: "Something went wrong. Please try again.",
              }
            : m
        )
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen overflow-hidden bg-[#0f1117]">
      <Sidebar
        datasets={datasets}
        activeId={activeId}
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed((v) => !v)}
        onSelect={setActiveId}
        onUpload={handleUpload}
        onDelete={handleDelete}
        uploading={uploading}
      />
      <DropZone onUpload={handleUpload} disabled={uploading}>
        <main className="flex flex-1 flex-col overflow-hidden">
          {activeDataset && (
            <DataPreview
              dataset={activeDataset}
              collapsed={!previewOpen}
              onToggle={() => setPreviewOpen((v) => !v)}
            />
          )}
          <SessionList
            sessions={sessions}
            activeSessionId={sessionId}
            onSelect={(id) => {
              if (id) loadSessionMessages(id);
              else {
                setSessionId(null);
                setMessages([]);
              }
            }}
          />
          <ChatPanel
            dataset={activeDataset}
            messages={messages}
            onSend={handleSend}
            loading={loading}
          />
        </main>
      </DropZone>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  );
}
