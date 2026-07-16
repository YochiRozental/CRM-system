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
  Divider,
  List,
  ListItem,
  ListItemText,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { getCustomer, type CustomerDetail } from "../api/mod002";
import { createProject, listProjects, PROJECT_STATUS_LABELS, type ProjectRead } from "../api/mod003";
import TasksPanel from "../components/TasksPanel";
import NotesPanel from "../components/NotesPanel";

export default function CustomerDetailPage() {
  const { partyId } = useParams<{ partyId: string }>();
  const navigate = useNavigate();
  const [detail, setDetail] = useState<CustomerDetail | null>(null);
  const [error, setError] = useState(false);
  const [projects, setProjects] = useState<ProjectRead[]>([]);
  const [projectDialogOpen, setProjectDialogOpen] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");

  const load = useCallback(() => {
    if (!partyId) return;
    getCustomer(partyId)
      .then(setDetail)
      .catch(() => setError(true));
    listProjects(partyId).then(setProjects).catch(() => {});
  }, [partyId]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleCreateProject() {
    if (!partyId || !projectName.trim()) return;
    await createProject({ party_id: partyId, name: projectName.trim(), description: projectDescription || undefined });
    setProjectDialogOpen(false);
    setProjectName("");
    setProjectDescription("");
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/customers")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס לקוח
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && <Typography color="error">שגיאה בטעינת הלקוח</Typography>}
        {!detail && !error && <Typography color="text.secondary">טוען...</Typography>}

        {detail && (
          <>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <Box>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>
                    {detail.party.display_name}
                  </Typography>
                  <Typography color="text.secondary">
                    {[detail.party.phone_raw, detail.party.email_raw, detail.party.city]
                      .filter(Boolean)
                      .join(" · ")}
                  </Typography>
                </Box>
                <Chip label={detail.party.party_type === "organization" ? "ארגון" : "אדם פרטי"} />
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Typography variant="body2" sx={{ mb: 1 }}>
                תפקידים:
              </Typography>
              <Stack direction="row" spacing={1}>
                {detail.roles.map((r) => (
                  <Chip
                    key={r.id}
                    label={r.role_type}
                    color={r.valid_to === null ? "success" : "default"}
                    size="small"
                  />
                ))}
              </Stack>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 1 }}>
                אנשי קשר וקשרים
              </Typography>
              {detail.relationships.length === 0 && (
                <Typography color="text.secondary">אין קשרים רשומים</Typography>
              )}
              <List dense>
                {detail.relationships.map((rel) => {
                  const isFrom = rel.from_party_id === detail.party.id;
                  const other = isFrom ? rel.to_party : rel.from_party;
                  return (
                    <ListItem key={rel.id} disableGutters>
                      <ListItemText
                        primary={`${rel.role}${rel.is_primary ? " (ראשי)" : ""} — ${other?.display_name ?? "—"}`}
                      />
                    </ListItem>
                  );
                })}
              </List>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 1 }}>
                נכסים
              </Typography>
              {detail.property_links.length === 0 && (
                <Typography color="text.secondary">אין נכסים משויכים</Typography>
              )}
              <List dense>
                {detail.property_links.map((link) => (
                  <ListItem
                    key={link.id}
                    disableGutters
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/properties/${link.property_id}`)}
                  >
                    <ListItemText primary={`${link.relation_type} — נכס ${link.property_id.slice(0, 8)}`} />
                  </ListItem>
                ))}
              </List>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 1 }}>
                <Typography variant="h6">פרויקטים</Typography>
                <Button size="small" variant="outlined" onClick={() => setProjectDialogOpen(true)}>
                  פרויקט חדש
                </Button>
              </Stack>
              {projects.length === 0 && <Typography color="text.secondary">אין פרויקטים</Typography>}
              <List dense>
                {projects.map((p) => (
                  <ListItem
                    key={p.id}
                    disableGutters
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/projects/${p.id}`)}
                  >
                    <ListItemText
                      primary={p.name}
                      secondary={PROJECT_STATUS_LABELS[p.status]}
                    />
                  </ListItem>
                ))}
              </List>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <TasksPanel context={{ party_id: detail.party.id }} primaryContextType="party" />
            </Paper>

            <Paper sx={{ p: 3 }}>
              <NotesPanel context={{ party_id: detail.party.id }} primaryContextType="party" />
            </Paper>
          </>
        )}
      </Container>

      <Dialog open={projectDialogOpen} onClose={() => setProjectDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>פרויקט חדש</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField
            label="שם הפרויקט"
            value={projectName}
            onChange={(e) => setProjectName(e.target.value)}
            required
            fullWidth
            autoFocus
          />
          <TextField
            label="תיאור (אופציונלי)"
            value={projectDescription}
            onChange={(e) => setProjectDescription(e.target.value)}
            fullWidth
            multiline
            rows={2}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setProjectDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreateProject} disabled={!projectName.trim()}>
            צור פרויקט
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
