import { useEffect, useState, useCallback } from "react";
import {
  Box,
  Typography,
  List,
  ListItem,
  ListItemText,
  Checkbox,
  TextField,
  Button,
  Select,
  MenuItem,
  Stack,
} from "@mui/material";
import {
  createTask,
  listTasks,
  updateTaskStatus,
  TASK_STATUS_LABELS,
  type TaskContext,
  type TaskPriority,
  type PrimaryContextType,
} from "../api/mod003";

interface TasksPanelProps {
  context: TaskContext;
  primaryContextType: PrimaryContextType;
}

export default function TasksPanel({ context, primaryContextType }: TasksPanelProps) {
  const [tasks, setTasks] = useState<Awaited<ReturnType<typeof listTasks>> | null>(null);
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("medium");

  const load = useCallback(() => {
    listTasks(context).then(setTasks);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [JSON.stringify(context)]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleAdd() {
    if (!title.trim()) return;
    await createTask(context, primaryContextType, title.trim(), priority);
    setTitle("");
    load();
  }

  async function toggleDone(taskId: string, currentlyDone: boolean) {
    await updateTaskStatus(taskId, currentlyDone ? "open" : "done");
    load();
  }

  return (
    <Box>
      <Typography variant="h6" sx={{ mb: 1 }}>
        משימות
      </Typography>

      {tasks && tasks.length === 0 && <Typography color="text.secondary">אין משימות</Typography>}

      <List dense>
        {tasks?.map((task) => (
          <ListItem key={task.id} disableGutters>
            <Checkbox
              checked={task.status === "done"}
              onChange={() => toggleDone(task.id, task.status === "done")}
            />
            <ListItemText
              primary={task.title}
              secondary={`${TASK_STATUS_LABELS[task.status]} · עדיפות: ${task.priority}`}
              sx={task.status === "done" ? { textDecoration: "line-through", opacity: 0.6 } : undefined}
            />
          </ListItem>
        ))}
      </List>

      <Stack direction="row" spacing={1} sx={{ mt: 1 }}>
        <TextField
          size="small"
          placeholder="משימה חדשה..."
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          fullWidth
        />
        <Select size="small" value={priority} onChange={(e) => setPriority(e.target.value as TaskPriority)}>
          <MenuItem value="low">נמוכה</MenuItem>
          <MenuItem value="medium">בינונית</MenuItem>
          <MenuItem value="high">גבוהה</MenuItem>
          <MenuItem value="urgent">דחוף</MenuItem>
        </Select>
        <Button variant="outlined" onClick={handleAdd} disabled={!title.trim()}>
          הוסף
        </Button>
      </Stack>
    </Box>
  );
}
