import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  Button,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
  Stack,
  Divider,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import DeleteIcon from "@mui/icons-material/Delete";
import {
  createTaskTemplate,
  listTaskTemplates,
  type TaskTemplateRead,
  type TaskTemplateItemInput,
} from "../api/taskTemplates";
import type { TaskPriority } from "../api/mod003";

const PRIORITY_LABELS: Record<TaskPriority, string> = {
  low: "נמוכה",
  medium: "בינונית",
  high: "גבוהה",
  urgent: "דחוף",
};

export default function TaskTemplatesPage() {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<TaskTemplateRead[] | null>(null);
  const [error, setError] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [items, setItems] = useState<TaskTemplateItemInput[]>([
    { title: "", priority: "medium" },
  ]);

  function load() {
    listTaskTemplates()
      .then(setTemplates)
      .catch(() => setError(true));
  }

  useEffect(() => {
    load();
  }, []);

  function addItemRow() {
    setItems([...items, { title: "", priority: "medium" }]);
  }

  function removeItemRow(index: number) {
    setItems(items.filter((_, i) => i !== index));
  }

  function updateItem(index: number, patch: Partial<TaskTemplateItemInput>) {
    setItems(items.map((item, i) => (i === index ? { ...item, ...patch } : item)));
  }

  async function handleCreate() {
    const validItems = items.filter((i) => i.title.trim());
    if (!name.trim() || validItems.length === 0) return;
    await createTaskTemplate(name.trim(), description || undefined, validItems);
    setDialogOpen(false);
    setName("");
    setDescription("");
    setItems([{ title: "", priority: "medium" }]);
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
            תבניות משימות
          </Typography>
          <Button
            color="inherit"
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
          >
            תבנית חדשה
          </Button>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          תבנית מגדירה רשימת משימות קבועה. מכרטיס פרויקט אפשר לבחור תבנית
          ולהחיל אותה — כל המשימות שבתבנית ייווצרו אוטומטית עבור אותו פרויקט.
        </Typography>

        {error && <Typography color="error">שגיאה בטעינת התבניות</Typography>}
        {!error && templates === null && <Typography color="text.secondary">טוען...</Typography>}
        {templates && templates.length === 0 && (
          <Typography color="text.secondary">אין עדיין תבניות. לחצי "תבנית חדשה" כדי להתחיל.</Typography>
        )}

        <Stack spacing={2}>
          {templates?.map((template) => (
            <Paper key={template.id} sx={{ p: 3 }}>
              <Typography variant="h6">{template.name}</Typography>
              {template.description && (
                <Typography color="text.secondary" sx={{ mb: 1 }}>
                  {template.description}
                </Typography>
              )}
              <Divider sx={{ my: 1 }} />
              <List dense>
                {template.items.map((item) => (
                  <ListItem key={item.id} disableGutters>
                    <ListItemText
                      primary={item.title}
                      secondary={
                        item.relative_due_days != null
                          ? `יעד: ${item.relative_due_days} ימים מתחילת הפרויקט`
                          : undefined
                      }
                    />
                    <Chip size="small" label={PRIORITY_LABELS[item.priority]} sx={{ ml: 1 }} />
                  </ListItem>
                ))}
              </List>
            </Paper>
          ))}
        </Stack>
      </Container>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>תבנית משימות חדשה</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField label="שם התבנית" value={name} onChange={(e) => setName(e.target.value)} fullWidth autoFocus />
          <TextField
            label="תיאור (אופציונלי)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            fullWidth
          />

          <Typography variant="subtitle2">משימות בתבנית</Typography>
          {items.map((item, index) => (
            <Stack key={index} direction="row" spacing={1} sx={{ alignItems: "center" }}>
              <TextField
                size="small"
                placeholder="שם המשימה"
                value={item.title}
                onChange={(e) => updateItem(index, { title: e.target.value })}
                fullWidth
              />
              <Select
                size="small"
                value={item.priority}
                onChange={(e) => updateItem(index, { priority: e.target.value as TaskPriority })}
              >
                <MenuItem value="low">נמוכה</MenuItem>
                <MenuItem value="medium">בינונית</MenuItem>
                <MenuItem value="high">גבוהה</MenuItem>
                <MenuItem value="urgent">דחוף</MenuItem>
              </Select>
              <TextField
                size="small"
                type="number"
                placeholder="ימים ליעד"
                value={item.relative_due_days ?? ""}
                onChange={(e) =>
                  updateItem(index, {
                    relative_due_days: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                sx={{ width: 110 }}
              />
              <IconButton size="small" onClick={() => removeItemRow(index)} disabled={items.length === 1}>
                <DeleteIcon fontSize="small" />
              </IconButton>
            </Stack>
          ))}
          <Button size="small" startIcon={<AddIcon />} onClick={addItemRow} sx={{ alignSelf: "flex-start" }}>
            הוסף משימה
          </Button>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreate} disabled={!name.trim()}>
            צור תבנית
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
