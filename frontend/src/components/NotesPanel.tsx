import { useEffect, useState, useCallback } from "react";
import { Box, Typography, Stack, TextField, Button } from "@mui/material";
import { createNote, listTimeline, type TaskContext, type PrimaryContextType } from "../api/mod003";

interface NotesPanelProps {
  context: TaskContext;
  primaryContextType: PrimaryContextType;
}

export default function NotesPanel({ context, primaryContextType }: NotesPanelProps) {
  const [events, setEvents] = useState<Awaited<ReturnType<typeof listTimeline>> | null>(null);
  const [text, setText] = useState("");

  const load = useCallback(() => {
    listTimeline(context).then(setEvents);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [JSON.stringify(context)]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleAdd() {
    if (!text.trim()) return;
    await createNote(context, primaryContextType, text.trim());
    setText("");
    load();
  }

  return (
    <Box>
      <Typography variant="h6" sx={{ mb: 1 }}>
        Timeline
      </Typography>

      {events && events.length === 0 && <Typography color="text.secondary">אין עדיין פעילות</Typography>}

      <Stack spacing={1.5} sx={{ mb: 2 }}>
        {events?.map((event) => (
          <Box key={event.id} sx={{ borderRight: "3px solid", borderColor: "primary.main", pr: 2 }}>
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {event.event_type}
            </Typography>
            {event.description && (
              <Typography variant="body2" color="text.secondary">
                {event.description}
              </Typography>
            )}
            <Typography variant="caption" color="text.secondary">
              {new Date(event.created_at).toLocaleString("he-IL")}
            </Typography>
          </Box>
        ))}
      </Stack>

      <Stack direction="row" spacing={1}>
        <TextField
          size="small"
          placeholder="הוסף הערה..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          fullWidth
          multiline
          maxRows={3}
        />
        <Button variant="outlined" onClick={handleAdd} disabled={!text.trim()}>
          הוסף
        </Button>
      </Stack>
    </Box>
  );
}
