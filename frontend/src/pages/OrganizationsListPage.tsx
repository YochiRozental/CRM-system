import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  IconButton,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Alert,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { createOrganization, listOrganizations, type OrganizationRead } from "../api/mod002";

export default function OrganizationsListPage() {
  const [orgs, setOrgs] = useState<OrganizationRead[] | null>(null);
  const [error, setError] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [legalName, setLegalName] = useState("");
  const [companyNumber, setCompanyNumber] = useState("");
  const [city, setCity] = useState("");
  const [createError, setCreateError] = useState<string | null>(null);
  const navigate = useNavigate();

  function load() {
    listOrganizations()
      .then(setOrgs)
      .catch(() => setError(true));
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate() {
    setCreateError(null);
    try {
      await createOrganization({
        legal_name: legalName,
        company_number: companyNumber || undefined,
        city: city || undefined,
      });
      setDialogOpen(false);
      setLegalName("");
      setCompanyNumber("");
      setCity("");
      load();
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      setCreateError(
        status === 409 ? "כבר קיים ארגון עם מספר ח.פ זהה" : "שגיאה ביצירת הארגון"
      );
    }
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
            ארגונים
          </Typography>
          <Button
            color="inherit"
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
          >
            ארגון חדש
          </Button>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת הארגונים</Typography>
            </Box>
          )}
          {!error && orgs === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {orgs && orgs.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">אין עדיין ארגונים במערכת.</Typography>
            </Box>
          )}
          {orgs && orgs.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>שם</TableCell>
                  <TableCell>ח.פ</TableCell>
                  <TableCell>עיר</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {orgs.map((org) => (
                  <TableRow
                    key={org.party_id}
                    hover
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/organizations/${org.party_id}`)}
                  >
                    <TableCell>{org.legal_name}</TableCell>
                    <TableCell>{org.company_number ?? "—"}</TableCell>
                    <TableCell>{org.party.city ?? "—"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </Paper>
      </Container>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>ארגון חדש</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField
            label="שם הארגון"
            value={legalName}
            onChange={(e) => setLegalName(e.target.value)}
            required
            fullWidth
            autoFocus
          />
          <TextField
            label="מספר ח.פ (אופציונלי)"
            value={companyNumber}
            onChange={(e) => setCompanyNumber(e.target.value)}
            fullWidth
          />
          <TextField label="עיר" value={city} onChange={(e) => setCity(e.target.value)} fullWidth />
          {createError && <Alert severity="error">{createError}</Alert>}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreate} disabled={!legalName}>
            צור ארגון
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
