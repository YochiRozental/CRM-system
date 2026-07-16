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
  Chip,
  IconButton,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { listProjects, PROJECT_STATUS_LABELS, type ProjectRead, type ProjectStatus } from "../api/mod003";

function statusColor(status: ProjectStatus): "default" | "success" | "warning" | "error" | "info" {
  if (status === "completed") return "success";
  if (status === "cancelled") return "error";
  if (status === "active") return "info";
  return "warning";
}

export default function ProjectsListPage() {
  const [projects, setProjects] = useState<ProjectRead[] | null>(null);
  const [error, setError] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    listProjects()
      .then(setProjects)
      .catch(() => setError(true));
  }, []);

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
            פרויקטים
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת הפרויקטים</Typography>
            </Box>
          )}
          {!error && projects === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {projects && projects.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">
                אין עדיין פרויקטים. פרויקט נוצר מתוך כרטיס לקוח.
              </Typography>
            </Box>
          )}
          {projects && projects.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>שם</TableCell>
                  <TableCell>לקוח</TableCell>
                  <TableCell>סטטוס</TableCell>
                  <TableCell>נוצר</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {projects.map((p) => (
                  <TableRow
                    key={p.id}
                    hover
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/projects/${p.id}`)}
                  >
                    <TableCell>{p.name}</TableCell>
                    <TableCell>{p.party?.display_name ?? "—"}</TableCell>
                    <TableCell>
                      <Chip size="small" label={PROJECT_STATUS_LABELS[p.status]} color={statusColor(p.status)} />
                    </TableCell>
                    <TableCell>{new Date(p.created_at).toLocaleDateString("he-IL")}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </Paper>
      </Container>
    </Box>
  );
}
