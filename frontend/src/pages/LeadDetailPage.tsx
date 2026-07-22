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
  DialogContentText,
  DialogActions,
  TextField,
  Alert,
  Link,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import {
  getLead,
  updateLeadStatus,
  updateLeadDetails,
  convertLead,
  LEAD_STATUS_LABELS,
  type LeadRead,
  type LeadStatus,
} from "../api/leads";
import { listUsers, type UserListItem } from "../api/users";
import TasksPanel from "../components/TasksPanel";
import NotesPanel from "../components/NotesPanel";
import MessagesPanel from "../components/MessagesPanel";

export default function LeadDetailPage() {
  const { leadId } = useParams<{ leadId: string }>();
  const navigate = useNavigate();
  const [lead, setLead] = useState<LeadRead | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [users, setUsers] = useState<UserListItem[]>([]);

  const [convertOpen, setConvertOpen] = useState(false);
  const [convertNote, setConvertNote] = useState("");
  const [convertPhone, setConvertPhone] = useState("");
  const [convertEmail, setConvertEmail] = useState("");
  const [convertCity, setConvertCity] = useState("");
  const [convertAddress, setConvertAddress] = useState("");
  const [convertPaymentTerms, setConvertPaymentTerms] = useState("");
  const [convertAccountManagerId, setConvertAccountManagerId] = useState("");
  const [convertCustomerNotes, setConvertCustomerNotes] = useState("");

  const load = useCallback(() => {
    if (!leadId) return;
    getLead(leadId).then(setLead).catch(() => setError("שגיאה בטעינת הליד"));
  }, [leadId]);

  useEffect(() => {
    load();
    listUsers().then(setUsers).catch(() => {});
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

  async function handleAssigneeChange(userId: string) {
    if (!leadId) return;
    await updateLeadDetails(leadId, { assigned_user_id: userId || undefined });
    load();
  }

  async function handleReminderChange(dateStr: string) {
    if (!leadId) return;
    await updateLeadDetails(leadId, { reminder_date: dateStr || null });
    load();
  }

  function openConvertDialog() {
    if (!lead) return;
    // Pre-fill with current data so the user reviews/corrects rather than re-typing.
    setConvertPhone(lead.party?.phone_raw ?? "");
    setConvertEmail(lead.party?.email_raw ?? "");
    setConvertCity(lead.party?.city ?? "");
    setConvertAddress("");
    setConvertPaymentTerms("");
    setConvertAccountManagerId("");
    setConvertCustomerNotes("");
    setConvertNote("");
    setConvertOpen(true);
  }

  async function handleConvert() {
    if (!leadId) return;
    try {
      await convertLead(leadId, {
        note: convertNote || undefined,
        phone: convertPhone || undefined,
        email: convertEmail || undefined,
        address: convertAddress || undefined,
        city: convertCity || undefined,
        preferred_payment_terms: convertPaymentTerms || undefined,
        assigned_account_manager_id: convertAccountManagerId || undefined,
        customer_notes: convertCustomerNotes || undefined,
      });
      setConvertOpen(false);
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
                  <Link
                    component="button"
                    variant="h5"
                    underline="hover"
                    sx={{ fontWeight: 700 }}
                    onClick={() => navigate(`/customers/${lead.party_id}`)}
                  >
                    {lead.party?.display_name ?? "—"}
                  </Link>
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
                  <Button variant="outlined" onClick={openConvertDialog}>
                    המרה ללקוח
                  </Button>
                )}
                {lead.status === "signed" && <Chip color="success" label="הומר ללקוח" />}
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Stack direction="row" spacing={2} sx={{ alignItems: "center", flexWrap: "wrap" }}>
                <Typography variant="body2">אחראי:</Typography>
                <Select
                  size="small"
                  displayEmpty
                  value={lead.assigned_user_id ?? ""}
                  onChange={(e) => handleAssigneeChange(e.target.value)}
                >
                  <MenuItem value="">
                    <em>ללא</em>
                  </MenuItem>
                  {users.map((u) => (
                    <MenuItem key={u.id} value={u.id}>
                      {u.name}
                    </MenuItem>
                  ))}
                </Select>

                <Typography variant="body2">תזכורת:</Typography>
                <TextField
                  size="small"
                  type="date"
                  value={lead.reminder_date ?? ""}
                  onChange={(e) => handleReminderChange(e.target.value)}
                  slotProps={{ inputLabel: { shrink: true } }}
                />
              </Stack>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <TasksPanel context={{ lead_id: lead.id, party_id: lead.party_id }} primaryContextType="lead" />
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <NotesPanel context={{ lead_id: lead.id }} primaryContextType="lead" />
            </Paper>

            <Paper sx={{ p: 3 }}>
              <MessagesPanel leadId={lead.id} />
            </Paper>
          </>
        )}
      </Container>

      <Dialog open={convertOpen} onClose={() => setConvertOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>המרת ליד ללקוח</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <DialogContentText>
            הפעולה תוסיף תפקיד "לקוח" לגורם — ללא יצירת רשומה חדשה וללא
            אובדן היסטוריית הליד. אנא ודאו/עדכנו את הפרטים הבאים לפני האישור:
          </DialogContentText>

          <Typography variant="subtitle2" sx={{ mt: 1 }}>
            פרטי קשר
          </Typography>
          <Box sx={{ display: "flex", gap: 2 }}>
            <TextField
              label="טלפון"
              value={convertPhone}
              onChange={(e) => setConvertPhone(e.target.value)}
              fullWidth
            />
            <TextField
              label="דוא״ל"
              value={convertEmail}
              onChange={(e) => setConvertEmail(e.target.value)}
              fullWidth
            />
          </Box>
          <Box sx={{ display: "flex", gap: 2 }}>
            <TextField
              label="עיר"
              value={convertCity}
              onChange={(e) => setConvertCity(e.target.value)}
              fullWidth
            />
            <TextField
              label="כתובת"
              value={convertAddress}
              onChange={(e) => setConvertAddress(e.target.value)}
              fullWidth
            />
          </Box>

          <Typography variant="subtitle2" sx={{ mt: 1 }}>
            פרטי לקוח
          </Typography>
          <TextField
            label="תנאי תשלום מועדפים"
            value={convertPaymentTerms}
            onChange={(e) => setConvertPaymentTerms(e.target.value)}
            fullWidth
          />
          <Select
            displayEmpty
            value={convertAccountManagerId}
            onChange={(e) => setConvertAccountManagerId(e.target.value)}
            fullWidth
          >
            <MenuItem value="">
              <em>מנהל לקוח — ללא</em>
            </MenuItem>
            {users.map((u) => (
              <MenuItem key={u.id} value={u.id}>
                {u.name}
              </MenuItem>
            ))}
          </Select>
          <TextField
            label="הערות לקוח"
            value={convertCustomerNotes}
            onChange={(e) => setConvertCustomerNotes(e.target.value)}
            fullWidth
            multiline
            rows={2}
          />
          <TextField
            label="הערת המרה (אופציונלי)"
            value={convertNote}
            onChange={(e) => setConvertNote(e.target.value)}
            fullWidth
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
