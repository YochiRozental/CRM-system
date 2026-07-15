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
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { createProperty, listProperties, type PropertyRead } from "../api/mod002";

export default function PropertiesListPage() {
  const [properties, setProperties] = useState<PropertyRead[] | null>(null);
  const [error, setError] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [name, setName] = useState("");
  const [gush, setGush] = useState("");
  const [helka, setHelka] = useState("");
  const [city, setCity] = useState("");
  const navigate = useNavigate();

  function load() {
    listProperties()
      .then(setProperties)
      .catch(() => setError(true));
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate() {
    await createProperty({
      name: name || undefined,
      gush: gush || undefined,
      helka: helka || undefined,
      city: city || undefined,
    });
    setDialogOpen(false);
    setName("");
    setGush("");
    setHelka("");
    setCity("");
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
            נכסים ומגרשים
          </Typography>
          <Button
            color="inherit"
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
          >
            נכס חדש
          </Button>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת הנכסים</Typography>
            </Box>
          )}
          {!error && properties === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {properties && properties.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">אין עדיין נכסים במערכת.</Typography>
            </Box>
          )}
          {properties && properties.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>שם</TableCell>
                  <TableCell>גוש</TableCell>
                  <TableCell>חלקה</TableCell>
                  <TableCell>עיר</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {properties.map((p) => (
                  <TableRow
                    key={p.id}
                    hover
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/properties/${p.id}`)}
                  >
                    <TableCell>{p.name ?? "—"}</TableCell>
                    <TableCell>{p.gush ?? "—"}</TableCell>
                    <TableCell>{p.helka ?? "—"}</TableCell>
                    <TableCell>{p.city ?? "—"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </Paper>
      </Container>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>נכס חדש</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField label="שם הנכס" value={name} onChange={(e) => setName(e.target.value)} fullWidth autoFocus />
          <Box sx={{ display: "flex", gap: 2 }}>
            <TextField label="גוש" value={gush} onChange={(e) => setGush(e.target.value)} fullWidth />
            <TextField label="חלקה" value={helka} onChange={(e) => setHelka(e.target.value)} fullWidth />
          </Box>
          <TextField label="עיר" value={city} onChange={(e) => setCity(e.target.value)} fullWidth />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreate}>
            צור נכס
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
