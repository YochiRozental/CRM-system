import { useEffect, useMemo, useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import {
  Typography,
  Box,
  Container,
  Paper,
  Button,
  Stack,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Checkbox,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControlLabel,
  Select,
  MenuItem,
  Divider,
} from "@mui/material";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import ChevronLeftIcon from "@mui/icons-material/ChevronLeft";
import TodayIcon from "@mui/icons-material/Today";
import AddIcon from "@mui/icons-material/Add";
import SettingsIcon from "@mui/icons-material/Settings";
import { getWorkBoard, createMeeting, type CalendarItem } from "../api/calendar";
import { updateTaskStatus, TASK_STATUS_LABELS } from "../api/mod003";
import {
  getWorkBoardPreferences,
  updateWorkBoardPreferences,
  type WorkBoardPreferences,
} from "../api/preferences";

const WEEKDAY_LABELS = ["א'", "ב'", "ג'", "ד'", "ה'", "ו'", "ש'"];
const MONTH_LABELS = [
  "ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני",
  "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר",
];

function toDateKey(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function buildMonthMatrix(year: number, month: number): Date[][] {
  const firstOfMonth = new Date(year, month, 1);
  const startOffset = firstOfMonth.getDay();
  const gridStart = new Date(year, month, 1 - startOffset);

  const weeks: Date[][] = [];
  const cursor = new Date(gridStart);
  for (let w = 0; w < 6; w++) {
    const week: Date[] = [];
    for (let d = 0; d < 7; d++) {
      week.push(new Date(cursor));
      cursor.setDate(cursor.getDate() + 1);
    }
    weeks.push(week);
  }
  return weeks;
}

export default function WorkBoardPage() {
  const navigate = useNavigate();
  const [viewYear, setViewYear] = useState(() => new Date().getFullYear());
  const [viewMonth, setViewMonth] = useState(() => new Date().getMonth());
  const [selectedDate, setSelectedDate] = useState(() => toDateKey(new Date()));
  const [items, setItems] = useState<CalendarItem[]>([]);
  const [error, setError] = useState(false);

  const [meetingDialogOpen, setMeetingDialogOpen] = useState(false);
  const [meetingTitle, setMeetingTitle] = useState("");
  const [meetingDate, setMeetingDate] = useState("");
  const [meetingStartTime, setMeetingStartTime] = useState("10:00");
  const [meetingEndTime, setMeetingEndTime] = useState("11:00");
  const [meetingLocation, setMeetingLocation] = useState("");

  const [settingsOpen, setSettingsOpen] = useState(false);
  const [prefs, setPrefs] = useState<WorkBoardPreferences | null>(null);

  useEffect(() => {
    getWorkBoardPreferences().then(setPrefs);
  }, []);

  const weeks = useMemo(() => buildMonthMatrix(viewYear, viewMonth), [viewYear, viewMonth]);

  const load = useCallback(() => {
    const start = toDateKey(weeks[0][0]);
    const end = toDateKey(weeks[weeks.length - 1][6]);
    getWorkBoard(start, end)
      .then(setItems)
      .catch(() => setError(true));
  }, [weeks]);

  useEffect(() => {
    load();
  }, [load]);

  const itemsByDate = useMemo(() => {
    const map = new Map<string, CalendarItem[]>();
    for (const item of items) {
      const list = map.get(item.date) ?? [];
      list.push(item);
      map.set(item.date, list);
    }
    return map;
  }, [items]);

  const todayKey = toDateKey(new Date());
  const selectedItems = (itemsByDate.get(selectedDate) ?? []).slice().sort((a, b) => {
    const at = a.start_time ?? "";
    const bt = b.start_time ?? "";
    return at.localeCompare(bt);
  });

  function goToToday() {
    const now = new Date();
    setViewYear(now.getFullYear());
    setViewMonth(now.getMonth());
    setSelectedDate(toDateKey(now));
  }

  function shiftMonth(delta: number) {
    const newDate = new Date(viewYear, viewMonth + delta, 1);
    setViewYear(newDate.getFullYear());
    setViewMonth(newDate.getMonth());
  }

  async function toggleTaskDone(item: CalendarItem) {
    if (item.item_type !== "task") return;
    await updateTaskStatus(item.id, item.status === "done" ? "open" : "done");
    load();
  }

  async function savePreferences(patch: Partial<WorkBoardPreferences>) {
    const updated = await updateWorkBoardPreferences(patch);
    setPrefs(updated);
    load();
  }

  function openMeetingDialog() {
    setMeetingTitle("");
    setMeetingDate(selectedDate);
    setMeetingStartTime("10:00");
    setMeetingEndTime("11:00");
    setMeetingLocation("");
    setMeetingDialogOpen(true);
  }

  async function handleCreateMeeting() {
    if (!meetingTitle.trim() || !meetingDate) return;
    await createMeeting({
      title: meetingTitle.trim(),
      location: meetingLocation || undefined,
      start_time: `${meetingDate}T${meetingStartTime}:00Z`,
      end_time: meetingEndTime ? `${meetingDate}T${meetingEndTime}:00Z` : undefined,
    });
    setMeetingDialogOpen(false);
    load();
  }


  return (
    <Box>
      <Container sx={{ py: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700, mb: 3 }}>
          לוח עבודה
        </Typography>

        {error && <Typography color="error">שגיאה בטעינת לוח העבודה</Typography>}

        <Paper sx={{ p: 2, mb: 3 }}>
          <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 2 }}>
            <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
              <IconButton onClick={() => shiftMonth(-1)}>
                <ChevronRightIcon />
              </IconButton>
              <Typography variant="h6" sx={{ minWidth: 140, textAlign: "center" }}>
                {MONTH_LABELS[viewMonth]} {viewYear}
              </Typography>
              <IconButton onClick={() => shiftMonth(1)}>
                <ChevronLeftIcon />
              </IconButton>
              <Button size="small" startIcon={<TodayIcon />} onClick={goToToday}>
                היום
              </Button>
            </Stack>
            <Stack direction="row" spacing={1}>
              <IconButton onClick={() => setSettingsOpen(true)}>
                <SettingsIcon />
              </IconButton>
              <Button size="small" variant="outlined" startIcon={<AddIcon />} onClick={() => navigate("/leads/new")}>
                ליד חדש
              </Button>
              <Button size="small" variant="contained" startIcon={<AddIcon />} onClick={openMeetingDialog}>
                פגישה חדשה
              </Button>
            </Stack>
          </Stack>

          <Box sx={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 0.5 }}>
            {WEEKDAY_LABELS.map((label) => (
              <Typography key={label} variant="caption" color="text.secondary" sx={{ textAlign: "center", fontWeight: 600 }}>
                {label}
              </Typography>
            ))}
            {weeks.flat().map((day) => {
              const key = toDateKey(day);
              const inMonth = day.getMonth() === viewMonth;
              const dayItems = itemsByDate.get(key) ?? [];
              const isSelected = key === selectedDate;
              const isToday = key === todayKey;
              return (
                <Box
                  key={key}
                  onClick={() => setSelectedDate(key)}
                  sx={{
                    cursor: "pointer",
                    borderRadius: 1,
                    p: 0.75,
                    minHeight: 56,
                    bgcolor: isSelected ? "primary.main" : isToday ? "action.selected" : "transparent",
                    color: isSelected ? "primary.contrastText" : inMonth ? "text.primary" : "text.disabled",
                    border: "1px solid",
                    borderColor: isSelected ? "primary.main" : "divider",
                  }}
                >
                  <Typography variant="body2" sx={{ fontWeight: isToday ? 700 : 400 }}>
                    {day.getDate()}
                  </Typography>
                  {dayItems.length > 0 && (
                    <Stack direction="row" spacing={0.3} sx={{ mt: 0.5, flexWrap: "wrap" }}>
                      {dayItems.slice(0, 3).map((it) => (
                        <Box
                          key={it.id}
                          sx={{
                            width: 6,
                            height: 6,
                            borderRadius: "50%",
                            bgcolor:
                              it.item_type === "meeting"
                                ? "secondary.main"
                                : it.item_type === "lead"
                                  ? "warning.main"
                                  : "success.main",
                          }}
                        />
                      ))}
                      {dayItems.length > 3 && (
                        <Typography variant="caption" sx={{ fontSize: 9 }}>
                          +{dayItems.length - 3}
                        </Typography>
                      )}
                    </Stack>
                  )}
                </Box>
              );
            })}
          </Box>
        </Paper>

        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>
            {selectedDate === todayKey ? "היום" : selectedDate}
          </Typography>
          {selectedItems.length === 0 && (
            <Typography color="text.secondary">אין משימות או פגישות ליום זה</Typography>
          )}
          <List dense>
            {selectedItems.map((item) => (
              <ListItem key={item.id} disableGutters>
                {item.item_type === "task" ? (
                  <>
                    <Checkbox checked={item.status === "done"} onChange={() => toggleTaskDone(item)} />
                    <ListItemText
                      primary={item.title}
                      secondary={`משימה · ${TASK_STATUS_LABELS[item.status as keyof typeof TASK_STATUS_LABELS] ?? item.status} · עדיפות: ${item.priority}`}
                      sx={item.status === "done" ? { textDecoration: "line-through", opacity: 0.6 } : undefined}
                    />
                  </>
                ) : item.item_type === "meeting" ? (
                  <ListItemText
                    primary={item.title}
                    secondary={[
                      "פגישה",
                      item.start_time
                        ? new Date(item.start_time).toLocaleTimeString("he-IL", { hour: "2-digit", minute: "2-digit" })
                        : null,
                      item.location,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  />
                ) : (
                  <ListItemText primary={item.title} secondary={`ליד · ${item.status ?? ""}`} />
                )}
              </ListItem>
            ))}
          </List>
        </Paper>
      </Container>

      <Dialog open={meetingDialogOpen} onClose={() => setMeetingDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>פגישה חדשה</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField
            label="כותרת"
            value={meetingTitle}
            onChange={(e) => setMeetingTitle(e.target.value)}
            fullWidth
            autoFocus
          />
          <TextField
            label="תאריך"
            type="date"
            value={meetingDate}
            onChange={(e) => setMeetingDate(e.target.value)}
            fullWidth
            slotProps={{ inputLabel: { shrink: true } }}
          />
          <Box sx={{ display: "flex", gap: 2 }}>
            <TextField
              label="שעת התחלה"
              type="time"
              value={meetingStartTime}
              onChange={(e) => setMeetingStartTime(e.target.value)}
              fullWidth
              slotProps={{ inputLabel: { shrink: true } }}
            />
            <TextField
              label="שעת סיום"
              type="time"
              value={meetingEndTime}
              onChange={(e) => setMeetingEndTime(e.target.value)}
              fullWidth
              slotProps={{ inputLabel: { shrink: true } }}
            />
          </Box>
          <TextField
            label="מיקום (אופציונלי)"
            value={meetingLocation}
            onChange={(e) => setMeetingLocation(e.target.value)}
            fullWidth
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setMeetingDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreateMeeting} disabled={!meetingTitle.trim()}>
            צור פגישה
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog open={settingsOpen} onClose={() => setSettingsOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>הגדרות לוח עבודה</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <Typography variant="body2" color="text.secondary">
            בחרי אילו נתונים יופיעו בלוח שלך, ולפי איזה תאריך הם ימוקמו.
          </Typography>

          {prefs && (
            <>
              <Divider />

              <Stack spacing={1}>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={prefs.show_tasks}
                      onChange={(e) => savePreferences({ show_tasks: e.target.checked })}
                    />
                  }
                  label="הצג משימות"
                />
                {prefs.show_tasks && (
                  <Box sx={{ pr: 4 }}>
                    <Typography variant="caption" color="text.secondary">
                      מיקום לפי:
                    </Typography>
                    <Select
                      size="small"
                      fullWidth
                      value={prefs.task_date_field}
                      onChange={(e) => savePreferences({ task_date_field: e.target.value as "due_date" | "created_at" })}
                    >
                      <MenuItem value="due_date">תאריך יעד</MenuItem>
                      <MenuItem value="created_at">תאריך יצירה</MenuItem>
                    </Select>
                  </Box>
                )}
              </Stack>

              <Divider />

              <FormControlLabel
                control={
                  <Checkbox
                    checked={prefs.show_meetings}
                    onChange={(e) => savePreferences({ show_meetings: e.target.checked })}
                  />
                }
                label="הצג פגישות"
              />

              <Divider />

              <Stack spacing={1}>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={prefs.show_leads}
                      onChange={(e) => savePreferences({ show_leads: e.target.checked })}
                    />
                  }
                  label="הצג לידים"
                />
                {prefs.show_leads && (
                  <Box sx={{ pr: 4 }}>
                    <Typography variant="caption" color="text.secondary">
                      מיקום לפי:
                    </Typography>
                    <Select
                      size="small"
                      fullWidth
                      value={prefs.lead_date_field}
                      onChange={(e) =>
                        savePreferences({ lead_date_field: e.target.value as "reminder_date" | "created_at" })
                      }
                    >
                      <MenuItem value="reminder_date">תאריך תזכורת</MenuItem>
                      <MenuItem value="created_at">תאריך פתיחה</MenuItem>
                    </Select>
                  </Box>
                )}
              </Stack>
            </>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSettingsOpen(false)}>סגור</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
