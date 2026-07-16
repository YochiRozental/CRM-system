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
  List,
  ListItem,
  ListItemText,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Select,
  MenuItem,
  TextField,
} from "@mui/material";
import EditIcon from "@mui/icons-material/Edit";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import {
  getProperty,
  getPropertyLinks,
  updateProperty,
  PROPERTY_RELATION_LABELS,
  type PropertyRead,
  type PartyPropertyLinkReadItem,
} from "../api/mod002";
import {
  linkProjectToProperty,
  listProjectsForProperty,
  listProjects,
  type ProjectPropertyLinkItem,
  type ProjectRead,
} from "../api/mod003";

export default function PropertyDetailPage() {
  const { propertyId } = useParams<{ propertyId: string }>();
  const navigate = useNavigate();
  const [property, setProperty] = useState<PropertyRead | null>(null);
  const [links, setLinks] = useState<PartyPropertyLinkReadItem[]>([]);
  const [projectLinks, setProjectLinks] = useState<ProjectPropertyLinkItem[]>([]);
  const [error, setError] = useState(false);
  const [linkDialogOpen, setLinkDialogOpen] = useState(false);
  const [allProjects, setAllProjects] = useState<ProjectRead[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");

  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [editName, setEditName] = useState("");
  const [editCity, setEditCity] = useState("");
  const [editAddress, setEditAddress] = useState("");
  const [editAuthority, setEditAuthority] = useState("");
  const [editGush, setEditGush] = useState("");
  const [editHelka, setEditHelka] = useState("");

  const load = useCallback(() => {
    if (!propertyId) return;
    getProperty(propertyId)
      .then(setProperty)
      .catch(() => setError(true));
    getPropertyLinks(propertyId)
      .then(setLinks)
      .catch(() => {});
    listProjectsForProperty(propertyId)
      .then(setProjectLinks)
      .catch(() => {});
  }, [propertyId]);

  useEffect(() => {
    load();
  }, [load]);

  function openEditDialog() {
    if (!property) return;
    setEditName(property.name ?? "");
    setEditCity(property.city ?? "");
    setEditAddress(property.address ?? "");
    setEditAuthority(property.authority ?? "");
    setEditGush(property.gush ?? "");
    setEditHelka(property.helka ?? "");
    setEditDialogOpen(true);
  }

  async function handleSaveEdit() {
    if (!propertyId) return;
    await updateProperty(propertyId, {
      name: editName || undefined,
      city: editCity || undefined,
      address: editAddress || undefined,
      authority: editAuthority || undefined,
      gush: editGush || undefined,
      helka: editHelka || undefined,
    });
    setEditDialogOpen(false);
    load();
  }

  async function openLinkDialog() {
    setSelectedProjectId("");
    const projects = await listProjects();
    setAllProjects(projects);
    setLinkDialogOpen(true);
  }

  async function handleLinkProject() {
    if (!propertyId || !selectedProjectId) return;
    await linkProjectToProperty(selectedProjectId, propertyId);
    setLinkDialogOpen(false);
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/properties")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס נכס
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && <Typography color="error">שגיאה בטעינת הנכס</Typography>}
        {!property && !error && <Typography color="text.secondary">טוען...</Typography>}

        {property && (
          <>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <Typography variant="h5" sx={{ fontWeight: 700 }}>
                  {property.name ?? "נכס ללא שם"}
                </Typography>
                <IconButton size="small" onClick={openEditDialog}>
                  <EditIcon fontSize="small" />
                </IconButton>
              </Stack>
              <Divider sx={{ my: 2 }} />
              <Stack spacing={0.5}>
                <Typography>גוש/חלקה: {property.gush ?? "—"} / {property.helka ?? "—"}</Typography>
                <Typography>עיר: {property.city ?? "—"}</Typography>
                <Typography>כתובת: {property.address ?? "—"}</Typography>
                <Typography>רשות: {property.authority ?? "—"}</Typography>
              </Stack>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 1 }}>
                גורמים משויכים
              </Typography>
              {links.length === 0 && <Typography color="text.secondary">אין גורמים משויכים לנכס</Typography>}
              <List dense>
                {links.map((link) => (
                  <ListItem key={link.id} disableGutters>
                    <ListItemText
                      primary={
                        <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
                          <span>{link.party?.display_name ?? "—"}</span>
                          <Chip size="small" label={PROPERTY_RELATION_LABELS[link.relation_type] ?? link.relation_type} />
                        </Stack>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            </Paper>

            <Paper sx={{ p: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 1 }}>
                <Typography variant="h6">פרויקטים</Typography>
                <Button size="small" variant="outlined" onClick={openLinkDialog}>
                  שיוך פרויקט
                </Button>
              </Stack>
              {projectLinks.length === 0 && <Typography color="text.secondary">אין פרויקטים משויכים</Typography>}
              <List dense>
                {projectLinks.map((link) => (
                  <ListItem
                    key={link.id}
                    disableGutters
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/projects/${link.project_id}`)}
                  >
                    <ListItemText primary={link.project_name ?? "פרויקט"} />
                  </ListItem>
                ))}
              </List>
            </Paper>
          </>
        )}
      </Container>

      <Dialog open={linkDialogOpen} onClose={() => setLinkDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>שיוך פרויקט לנכס</DialogTitle>
        <DialogContent sx={{ pt: 1 }}>
          <Select
            fullWidth
            displayEmpty
            value={selectedProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
          >
            <MenuItem value="">
              <em>בחר פרויקט...</em>
            </MenuItem>
            {allProjects.map((p) => (
              <MenuItem key={p.id} value={p.id}>
                {p.name}
              </MenuItem>
            ))}
          </Select>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setLinkDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleLinkProject} disabled={!selectedProjectId}>
            שייך
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog open={editDialogOpen} onClose={() => setEditDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>עריכת פרטי נכס</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField label="שם הנכס" value={editName} onChange={(e) => setEditName(e.target.value)} fullWidth />
          <Box sx={{ display: "flex", gap: 2 }}>
            <TextField label="גוש" value={editGush} onChange={(e) => setEditGush(e.target.value)} fullWidth />
            <TextField label="חלקה" value={editHelka} onChange={(e) => setEditHelka(e.target.value)} fullWidth />
          </Box>
          <TextField label="עיר" value={editCity} onChange={(e) => setEditCity(e.target.value)} fullWidth />
          <TextField
            label="כתובת"
            value={editAddress}
            onChange={(e) => setEditAddress(e.target.value)}
            fullWidth
          />
          <TextField
            label="רשות"
            value={editAuthority}
            onChange={(e) => setEditAuthority(e.target.value)}
            fullWidth
          />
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
