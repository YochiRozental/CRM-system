import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  Chip,
  Button,
  Stack,
} from "@mui/material";
import { fetchCurrentUser, fetchHealth, clearTokens, type CurrentUser, type HealthResponse } from "../api/client";

export default function DashboardPage() {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loadError, setLoadError] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCurrentUser()
      .then(setUser)
      .catch(() => {
        setLoadError(true);
        navigate("/login");
      });
    fetchHealth().then(setHealth).catch(() => setLoadError(true));
  }, [navigate]);

  function handleLogout() {
    clearTokens();
    navigate("/login");
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
            ARION — Office Operating System
          </Typography>
          {user && (
            <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
              <Typography variant="body2">{user.name}</Typography>
              <Button color="inherit" onClick={handleLogout}>
                התנתקות
              </Button>
            </Stack>
          )}
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            מודולים
          </Typography>
          <Stack direction="row" spacing={2} sx={{ flexWrap: "wrap" }}>
            <Button variant="contained" onClick={() => navigate("/leads")}>
              לידים
            </Button>
            <Button variant="contained" onClick={() => navigate("/customers")}>
              לקוחות
            </Button>
            <Button variant="contained" onClick={() => navigate("/organizations")}>
              ארגונים
            </Button>
            <Button variant="contained" onClick={() => navigate("/properties")}>
              נכסים
            </Button>
            <Button variant="contained" onClick={() => navigate("/projects")}>
              פרויקטים
            </Button>
            <Button variant="outlined" onClick={() => navigate("/task-templates")}>
              תבניות משימות
            </Button>
          </Stack>
        </Paper>

        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>
            סטטוס מערכת
          </Typography>
          {health ? (
            <Chip
              label={`API: ${health.status} · DB: ${health.database}`}
              color="success"
              variant="outlined"
            />
          ) : (
            <Chip label="בודק חיבור..." color="default" />
          )}
        </Paper>

        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>
            משתמש מחובר
          </Typography>
          {user ? (
            <Stack spacing={0.5}>
              <Typography>שם: {user.name}</Typography>
              <Typography>אימייל: {user.email}</Typography>
              <Typography>תפקיד: {user.role_name ?? "ללא"}</Typography>
            </Stack>
          ) : (
            <Typography color="text.secondary">
              {loadError ? "שגיאה בטעינת המשתמש" : "טוען..."}
            </Typography>
          )}
        </Paper>

        <Paper sx={{ p: 3, mt: 3 }} variant="outlined">
          <Typography variant="body2" color="text.secondary">
            מודולי Finance, Documents, AI Agents ואינטגרציות
            (WhatsApp/Calendar/חתימות) עדיין לא נבנו.
          </Typography>
        </Paper>
      </Container>
    </Box>
  );
}
