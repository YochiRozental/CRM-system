import { useEffect, useState, useCallback, useRef } from "react";
import { Box, Typography, Stack, TextField, Button, Avatar } from "@mui/material";
import { listLeadMessages, createLeadMessage, type LeadMessageRead } from "../api/leadMessages";
import { fetchCurrentUser } from "../api/client";

interface MessagesPanelProps {
  leadId: string;
}

const POLL_INTERVAL_MS = 10000;

export default function MessagesPanel({ leadId }: MessagesPanelProps) {
  const [messages, setMessages] = useState<LeadMessageRead[] | null>(null);
  const [currentUserId, setCurrentUserId] = useState<string | null>(null);
  const [text, setText] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  const load = useCallback(() => {
    listLeadMessages(leadId).then(setMessages);
  }, [leadId]);

  useEffect(() => {
    load();
    fetchCurrentUser().then((u) => setCurrentUserId(u.id)).catch(() => {});
    const interval = setInterval(load, POLL_INTERVAL_MS);
    return () => clearInterval(interval);
  }, [load]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ block: "nearest" });
  }, [messages]);

  async function handleSend() {
    if (!text.trim()) return;
    await createLeadMessage(leadId, text.trim());
    setText("");
    load();
  }

  return (
    <Box>
      <Typography variant="h6" sx={{ mb: 1 }}>
        הודעות צוות
      </Typography>

      {messages && messages.length === 0 && (
        <Typography color="text.secondary">אין עדיין הודעות</Typography>
      )}

      <Stack
        spacing={1.5}
        sx={{ mb: 2, maxHeight: 360, overflowY: "auto", pr: 0.5 }}
      >
        {messages?.map((message) => {
          const isOwn = message.author_user_id === currentUserId;
          return (
            <Box
              key={message.id}
              sx={{
                display: "flex",
                flexDirection: "column",
                alignItems: isOwn ? "flex-start" : "flex-end",
              }}
            >
              {!isOwn && (
                <Stack direction="row" spacing={0.5} sx={{ alignItems: "center", mb: 0.25 }}>
                  <Avatar sx={{ width: 20, height: 20, fontSize: 12 }}>
                    {message.author_name?.[0] ?? "?"}
                  </Avatar>
                  <Typography variant="caption" color="text.secondary">
                    {message.author_name ?? "משתמש"}
                  </Typography>
                </Stack>
              )}
              <Box
                sx={{
                  px: 1.5,
                  py: 1,
                  borderRadius: 2,
                  maxWidth: "80%",
                  bgcolor: isOwn ? "primary.main" : "action.hover",
                  color: isOwn ? "primary.contrastText" : "text.primary",
                }}
              >
                <Typography variant="body2" sx={{ whiteSpace: "pre-wrap" }}>
                  {message.body}
                </Typography>
              </Box>
              <Typography variant="caption" color="text.secondary" sx={{ mt: 0.25 }}>
                {new Date(message.created_at).toLocaleString("he-IL")}
              </Typography>
            </Box>
          );
        })}
        <div ref={bottomRef} />
      </Stack>

      <Stack direction="row" spacing={1}>
        <TextField
          size="small"
          placeholder="כתוב הודעה..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          fullWidth
          multiline
          maxRows={3}
        />
        <Button variant="outlined" onClick={handleSend} disabled={!text.trim()}>
          שלח
        </Button>
      </Stack>
    </Box>
  );
}
