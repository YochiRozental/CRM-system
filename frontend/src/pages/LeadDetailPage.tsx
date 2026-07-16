import { useEffect, useState, useCallback } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  IconButton,
  Chip,
  Stack,
  Select,
  MenuItem,
  Button,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Alert,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import {
  getLead,
  updateLeadStatus,
  convertLead,
  LEAD_STATUS_LABELS,
  type LeadRead,
  type LeadStatus,
} from "../api/leads";
import TasksPanel from "../components/TasksPanel";
import NotesPanel from "../components/NotesPanel";

export default function LeadDetailPage() {
  const { leadId } = useParams<{ leadId: string }>();
  const navigate = useNavigate();
  const [lead, setLead] = useState<LeadRead | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [convertOpen, setConvertOpen] = useState(false);
  const [convertNote, setConvertNote] = useState("");

  const load = useCallback(() => {
    if (!leadId) return;
    getLead(leadId).then(setLead).catch(() => setError("שגיאה בטעינת הליד"));
  }, [leadId]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleStatusChange(newStatus: LeadStatus) {
    if (!leadId) return;
    try {
      await updateLeadStatus(leadId, newStatus);
      load();
    } catch {
      setError("שגיאה בעדכון הסטטוס");
    }
  }

  async function handleConvert() {
    if (!leadId) return;
    try {
      await convertLead(leadId, convertNote || undefined);
      setConvertOpen(false);
      setConvertNote("");
      load();
    } catch {
      setError("שגיאה בהמרת הליד ללקוח");
    }
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/leads")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס ליד
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {!lead && !error && <Typography color="text.secondary">טוען...</Typography>}

        {lead && (
          <>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <Box>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>
                    {lead.party?.display_name ?? "—"}
                  </Typography>
                  <Typography color="text.secondary">
                    {[lead.party?.phone_raw, lead.party?.email_raw, lead.party?.city]
                      .filter(Boolean)
                      .join(" · ")}
                  </Typography>
                </Box>
                <Chip label={lead.party?.party_type === "organization" ? "ארגון" : "אדם פרטי"} />
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Stack direction="row" spacing={2} sx={{ alignItems: "center", flexWrap: "wrap" }}>
                <Typography variant="body2">סטטוס:</Typography>
                <Select
                  size="small"
                  value={lead.status}
                  onChange={(e) => handleStatusChange(e.target.value as LeadStatus)}
                >
                  {Object.entries(LEAD_STATUS_LABELS).map(([value, label]) => (
                    <MenuItem key={value} value={value}>
                      {label}
                    </MenuItem>
                  ))}
                </Select>

                <Typography variant="body2" color="text.secondary">
                  מקור: {lead.source ?? "—"}
                </Typography>

                {lead.status !== "signed" && (
                  <Button variant="outlined" onClick={() => setConvertOpen(true)}>
                    המרה ללקוח
                  </Button>
                )}
                {lead.status === "signed" && <Chip color="success" label="הומר ללקוח" />}
              </Stack>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <TasksPanel context={{ lead_id: lead.id, party_id: lead.party_id }} primaryContextType="lead" />
            </Paper>

            <Paper sx={{ p: 3 }}>
              <NotesPanel context={{ lead_id: lead.id }} primaryContextType="lead" />
            </Paper>
          </>
        )}
      </Container>

      <Dialog open={convertOpen} onClose={() => setConvertOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>המרת ליד ללקוח</DialogTitle>
        <DialogContent>
          <Typography sx={{ mb: 2 }} color="text.secondary">
            הפעולה תוסיף תפקיד "לקוח" לגורם — ללא יצירת רשומה חדשה וללא
            אובדן היסטוריית הליד.
          </Typography>
          <TextField
            label="הערה (אופציונלי)"
            value={convertNote}
            onChange={(e) => setConvertNote(e.target.value)}
            fullWidth
            multiline
            rows={2}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConvertOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleConvert}>
            אשר המרה
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
