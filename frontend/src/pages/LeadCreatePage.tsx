import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  TextField,
  Button,
  IconButton,
  ToggleButtonGroup,
  ToggleButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
  List,
  ListItemButton,
  ListItemText,
  Alert,
  Select,
  MenuItem,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { createLead, type PartyCandidate } from "../api/leads";
import { listUsers, type UserListItem } from "../api/users";

type PartyKind = "person" | "organization";

export default function LeadCreatePage() {
  const navigate = useNavigate();
  const [partyKind, setPartyKind] = useState<PartyKind>("person");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [legalName, setLegalName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [city, setCity] = useState("");
  const [source, setSource] = useState("ידני");
  const [assignedUserId, setAssignedUserId] = useState("");
  const [reminderDate, setReminderDate] = useState("");
  const [users, setUsers] = useState<UserListItem[]>([]);

  useEffect(() => {
    listUsers().then(setUsers).catch(() => {});
  }, []);

  const [candidates, setCandidates] = useState<PartyCandidate[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function buildPayload(opts: { existingPartyId?: string; forceNew?: boolean }) {
    return {
      ...(opts.existingPartyId
        ? { existing_party_id: opts.existingPartyId }
        : partyKind === "person"
          ? { person: { first_name: firstName, last_name: lastName } }
          : { organization: { legal_name: legalName } }),
      phone: phone || undefined,
      email: email || undefined,
      city: city || undefined,
      source: source || undefined,
      assigned_user_id: assignedUserId || undefined,
      reminder_date: reminderDate || undefined,
      force_create_new_party: opts.forceNew ?? false,
    };
  }

  async function submit(opts: { existingPartyId?: string; forceNew?: boolean } = {}) {
    setError(null);
    setSubmitting(true);
    try {
      const response = await createLead(buildPayload(opts));
      if (response.lead) {
        navigate(`/leads/${response.lead.id}`);
        return;
      }
      // Duplicate candidates found - ask the user how to proceed.
      setCandidates(response.duplicate_candidates);
    } catch {
      setError("שגיאה ביצירת הליד. בדקי שהשדות תקינים.");
    } finally {
      setSubmitting(false);
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    submit();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/leads")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            ליד חדש
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4, maxWidth: "sm !important" }}>
        <Paper sx={{ p: 3 }}>
          <Box component="form" onSubmit={handleSubmit} sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
            <ToggleButtonGroup
              value={partyKind}
              exclusive
              onChange={(_, v) => v && setPartyKind(v)}
              size="small"
            >
              <ToggleButton value="person">אדם פרטי</ToggleButton>
              <ToggleButton value="organization">ארגון</ToggleButton>
            </ToggleButtonGroup>

            {partyKind === "person" ? (
              <Box sx={{ display: "flex", gap: 2 }}>
                <TextField
                  label="שם פרטי"
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  required
                  fullWidth
                />
                <TextField
                  label="שם משפחה"
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  required
                  fullWidth
                />
              </Box>
            ) : (
              <TextField
                label="שם הארגון"
                value={legalName}
                onChange={(e) => setLegalName(e.target.value)}
                required
                fullWidth
              />
            )}

            <TextField
              label="טלפון"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              fullWidth
              placeholder="050-1234567"
            />
            <TextField
              label="דוא״ל"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              fullWidth
            />
            <TextField label="עיר" value={city} onChange={(e) => setCity(e.target.value)} fullWidth />
            <TextField
              label="מקור הפנייה"
              value={source}
              onChange={(e) => setSource(e.target.value)}
              fullWidth
            />

            <Select
              displayEmpty
              value={assignedUserId}
              onChange={(e) => setAssignedUserId(e.target.value)}
              fullWidth
            >
              <MenuItem value="">
                <em>אחראי — ללא</em>
              </MenuItem>
              {users.map((u) => (
                <MenuItem key={u.id} value={u.id}>
                  {u.name}
                </MenuItem>
              ))}
            </Select>

            <TextField
              label="תאריך לתזכורת"
              type="date"
              value={reminderDate}
              onChange={(e) => setReminderDate(e.target.value)}
              fullWidth
              slotProps={{ inputLabel: { shrink: true } }}
            />

            {error && <Alert severity="error">{error}</Alert>}

            <Button type="submit" variant="contained" size="large" disabled={submitting}>
              {submitting ? "יוצר..." : "צור ליד"}
            </Button>
          </Box>
        </Paper>
      </Container>

      <Dialog open={candidates !== null} onClose={() => setCandidates(null)} maxWidth="sm" fullWidth>
        <DialogTitle>נמצאו רשומות דומות</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ mb: 2 }}>
            כבר קיים גורם עם פרטים דומים (טלפון/דוא״ל תואם). אפשר לשייך את
            הליד החדש לרשומה הקיימת, או ליצור גורם חדש בכל זאת.
          </DialogContentText>
          <List>
            {candidates?.map((c) => (
              <ListItemButton
                key={c.party_id}
                onClick={() => submit({ existingPartyId: c.party_id })}
                sx={{ border: "1px solid", borderColor: "divider", borderRadius: 1, mb: 1 }}
              >
                <ListItemText
                  primary={c.display_name}
                  secondary={[c.phone, c.email].filter(Boolean).join(" · ")}
                />
              </ListItemButton>
            ))}
          </List>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCandidates(null)}>ביטול</Button>
          <Button onClick={() => submit({ forceNew: true })} color="warning">
            צור גורם חדש בכל זאת
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
