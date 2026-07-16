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
  Select,
  MenuItem,
  Divider,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import {
  getProject,
  updateProjectStatus,
  linkProjectToProperty,
  listPropertiesForProject,
  PROJECT_STATUS_LABELS,
  type ProjectRead,
  type ProjectStatus,
  type ProjectPropertyLinkItem,
} from "../api/mod003";
import { listProperties, type PropertyRead } from "../api/mod002";
import TasksPanel from "../components/TasksPanel";
import NotesPanel from "../components/NotesPanel";

export default function ProjectDetailPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const [project, setProject] = useState<ProjectRead | null>(null);
  const [error, setError] = useState(false);
  const [propertyLinks, setPropertyLinks] = useState<ProjectPropertyLinkItem[]>([]);
  const [linkDialogOpen, setLinkDialogOpen] = useState(false);
  const [allProperties, setAllProperties] = useState<PropertyRead[]>([]);
  const [selectedPropertyId, setSelectedPropertyId] = useState("");

  const load = useCallback(() => {
    if (!projectId) return;
    getProject(projectId)
      .then(setProject)
      .catch(() => setError(true));
    listPropertiesForProject(projectId).then(setPropertyLinks).catch(() => {});
  }, [projectId]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleStatusChange(newStatus: ProjectStatus) {
    if (!projectId) return;
    await updateProjectStatus(projectId, newStatus);
    load();
  }

  async function openLinkDialog() {
    setSelectedPropertyId("");
    const props = await listProperties();
    setAllProperties(props);
    setLinkDialogOpen(true);
  }

  async function handleLinkProperty() {
    if (!projectId || !selectedPropertyId) return;
    await linkProjectToProperty(projectId, selectedPropertyId);
    setLinkDialogOpen(false);
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/projects")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס פרויקט
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && <Typography color="error">שגיאה בטעינת הפרויקט</Typography>}
        {!project && !error && <Typography color="text.secondary">טוען...</Typography>}

        {project && (
          <>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <Box>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>
                    {project.name}
                  </Typography>
                  {project.description && (
                    <Typography color="text.secondary">{project.description}</Typography>
                  )}
                  {project.party && (
                    <Typography
                      variant="body2"
                      sx={{ mt: 1, cursor: "pointer", color: "primary.main" }}
                      onClick={() => navigate(`/customers/${project.party!.id}`)}
                    >
                      לקוח: {project.party.display_name}
                    </Typography>
                  )}
                </Box>
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
                <Typography variant="body2">סטטוס:</Typography>
                <Select
                  size="small"
                  value={project.status}
                  onChange={(e) => handleStatusChange(e.target.value as ProjectStatus)}
                >
                  {Object.entries(PROJECT_STATUS_LABELS).map(([value, label]) => (
                    <MenuItem key={value} value={value}>
                      {label}
                    </MenuItem>
                  ))}
                </Select>
              </Stack>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 1 }}>
                <Typography variant="h6">נכסים</Typography>
                <Button size="small" variant="outlined" onClick={openLinkDialog}>
                  שיוך נכס
                </Button>
              </Stack>
              {propertyLinks.length === 0 && <Typography color="text.secondary">אין נכסים משויכים</Typography>}
              <List dense>
                {propertyLinks.map((link) => (
                  <ListItem
                    key={link.id}
                    disableGutters
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/properties/${link.property_id}`)}
                  >
                    <ListItemText
                      primary={link.property?.name ?? "נכס ללא שם"}
                      secondary={
                        link.property?.gush ? `גוש ${link.property.gush} חלקה ${link.property.helka}` : undefined
                      }
                    />
                  </ListItem>
                ))}
              </List>
            </Paper>

            <Paper sx={{ p: 3, mb: 3 }}>
              <TasksPanel
                context={{ project_id: project.id, party_id: project.party_id }}
                primaryContextType="project"
              />
            </Paper>

            <Paper sx={{ p: 3 }}>
              <NotesPanel context={{ project_id: project.id }} primaryContextType="project" />
            </Paper>
          </>
        )}
      </Container>

      <Dialog open={linkDialogOpen} onClose={() => setLinkDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>שיוך נכס לפרויקט</DialogTitle>
        <DialogContent sx={{ pt: 1 }}>
          <Select
            fullWidth
            displayEmpty
            value={selectedPropertyId}
            onChange={(e) => setSelectedPropertyId(e.target.value)}
          >
            <MenuItem value="">
              <em>בחר נכס...</em>
            </MenuItem>
            {allProperties.map((p) => (
              <MenuItem key={p.id} value={p.id}>
                {p.name ?? "נכס ללא שם"} {p.gush ? `(גוש ${p.gush})` : ""}
              </MenuItem>
            ))}
          </Select>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setLinkDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleLinkProperty} disabled={!selectedPropertyId}>
            שייך
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
