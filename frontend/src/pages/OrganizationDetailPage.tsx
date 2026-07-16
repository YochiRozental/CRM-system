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
  Stack,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
} from "@mui/material";
import EditIcon from "@mui/icons-material/Edit";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { getOrganization, type OrganizationRead } from "../api/mod002";
import { getPartyEdit, updateParty, type PartyEditRead } from "../api/parties";

export default function OrganizationDetailPage() {
  const { partyId } = useParams<{ partyId: string }>();
  const navigate = useNavigate();
  const [org, setOrg] = useState<OrganizationRead | null>(null);
  const [error, setError] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [editData, setEditData] = useState<PartyEditRead | null>(null);

  const load = useCallback(() => {
    if (!partyId) return;
    getOrganization(partyId)
      .then(setOrg)
      .catch(() => setError(true));
  }, [partyId]);

  useEffect(() => {
    load();
  }, [load]);

  async function openEditDialog() {
    if (!partyId) return;
    const data = await getPartyEdit(partyId);
    setEditData(data);
    setEditDialogOpen(true);
  }

  async function handleSaveEdit() {
    if (!partyId || !editData) return;
    await updateParty(partyId, {
      phone: editData.phone ?? undefined,
      email: editData.email ?? undefined,
      address: editData.address ?? undefined,
      city: editData.city ?? undefined,
      legal_name: editData.legal_name ?? undefined,
      trade_name: editData.trade_name ?? undefined,
      company_number: editData.company_number ?? undefined,
      org_type: editData.org_type ?? undefined,
    });
    setEditDialogOpen(false);
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/organizations")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס ארגון
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && <Typography color="error">שגיאה בטעינת הארגון</Typography>}
        {!org && !error && <Typography color="text.secondary">טוען...</Typography>}
        {org && (
          <Paper sx={{ p: 3 }}>
            <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
              <Box>
                <Typography variant="h5" sx={{ fontWeight: 700 }}>
                  {org.legal_name}
                </Typography>
                {org.trade_name && <Typography color="text.secondary">שם מסחרי: {org.trade_name}</Typography>}
              </Box>
              <IconButton size="small" onClick={openEditDialog}>
                <EditIcon fontSize="small" />
              </IconButton>
            </Stack>
            <Divider sx={{ my: 2 }} />
            <Stack spacing={0.5}>
              <Typography>ח.פ: {org.company_number ?? "—"}</Typography>
              <Typography>עיר: {org.party.city ?? "—"}</Typography>
              <Typography>טלפון: {org.party.phone_raw ?? "—"}</Typography>
              <Typography>דוא״ל: {org.party.email_raw ?? "—"}</Typography>
            </Stack>
          </Paper>
        )}
      </Container>

      <Dialog open={editDialogOpen} onClose={() => setEditDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>עריכת פרטי ארגון</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          {editData && (
            <>
              <Box sx={{ display: "flex", gap: 2 }}>
                <TextField
                  label="שם הארגון"
                  value={editData.legal_name ?? ""}
                  onChange={(e) => setEditData({ ...editData, legal_name: e.target.value })}
                  fullWidth
                />
                <TextField
                  label="שם מסחרי"
                  value={editData.trade_name ?? ""}
                  onChange={(e) => setEditData({ ...editData, trade_name: e.target.value })}
                  fullWidth
                />
              </Box>
              <TextField
                label="מספר ח.פ"
                value={editData.company_number ?? ""}
                onChange={(e) => setEditData({ ...editData, company_number: e.target.value })}
                fullWidth
              />
              <Box sx={{ display: "flex", gap: 2 }}>
                <TextField
                  label="טלפון"
                  value={editData.phone ?? ""}
                  onChange={(e) => setEditData({ ...editData, phone: e.target.value })}
                  fullWidth
                />
                <TextField
                  label="דוא״ל"
                  value={editData.email ?? ""}
                  onChange={(e) => setEditData({ ...editData, email: e.target.value })}
                  fullWidth
                />
              </Box>
              <TextField
                label="עיר"
                value={editData.city ?? ""}
                onChange={(e) => setEditData({ ...editData, city: e.target.value })}
                fullWidth
              />
            </>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setEditDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleSaveEdit}>
            שמור
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
