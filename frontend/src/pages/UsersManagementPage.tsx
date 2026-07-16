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
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
  Alert,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { listUsersFull, listRoles, createUser, type UserFullRead, type RoleListItem } from "../api/users";

export default function UsersManagementPage() {
  const navigate = useNavigate();
  const [users, setUsers] = useState<UserFullRead[] | null>(null);
  const [roles, setRoles] = useState<RoleListItem[]>([]);
  const [error, setError] = useState(false);
  const [forbidden, setForbidden] = useState(false);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [roleName, setRoleName] = useState("");
  const [createError, setCreateError] = useState<string | null>(null);

  function load() {
    listUsersFull()
      .then(setUsers)
      .catch((err) => {
        if (err?.response?.status === 403) setForbidden(true);
        else setError(true);
      });
    listRoles()
      .then(setRoles)
      .catch(() => {});
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate() {
    setCreateError(null);
    try {
      await createUser({ name, email, password, role_name: roleName || undefined });
      setDialogOpen(false);
      setName("");
      setEmail("");
      setPassword("");
      setRoleName("");
      load();
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      setCreateError(status === 409 ? "כבר קיים משתמש עם אימייל זה" : "שגיאה ביצירת המשתמש");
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
            ניהול משתמשים
          </Typography>
          {!forbidden && (
            <Button
              color="inherit"
              variant="outlined"
              startIcon={<AddIcon />}
              onClick={() => setDialogOpen(true)}
            >
              עובד חדש
            </Button>
          )}
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {forbidden && (
          <Alert severity="warning">מסך זה מיועד למנהלים בלבד — אין לך הרשאה לצפות בו.</Alert>
        )}
        {error && <Alert severity="error">שגיאה בטעינת המשתמשים</Alert>}

        {!forbidden && !error && (
          <Paper>
            {users === null && (
              <Box sx={{ p: 3 }}>
                <Typography color="text.secondary">טוען...</Typography>
              </Box>
            )}
            {users && users.length > 0 && (
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>שם</TableCell>
                    <TableCell>אימייל</TableCell>
                    <TableCell>תפקיד</TableCell>
                    <TableCell>סטטוס</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {users.map((u) => (
                    <TableRow key={u.id}>
                      <TableCell>{u.name}</TableCell>
                      <TableCell>{u.email}</TableCell>
                      <TableCell>{u.role_name ?? "—"}</TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          label={u.is_active ? "פעיל" : "לא פעיל"}
                          color={u.is_active ? "success" : "default"}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </Paper>
        )}
      </Container>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>עובד חדש</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <TextField label="שם מלא" value={name} onChange={(e) => setName(e.target.value)} fullWidth autoFocus />
          <TextField
            label="אימייל"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            fullWidth
          />
          <TextField
            label="סיסמה זמנית"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            fullWidth
            helperText="לפחות 8 תווים"
          />
          <Select displayEmpty value={roleName} onChange={(e) => setRoleName(e.target.value)} fullWidth>
            <MenuItem value="">
              <em>תפקיד — ללא</em>
            </MenuItem>
            {roles.map((r) => (
              <MenuItem key={r.id} value={r.name}>
                {r.name}
              </MenuItem>
            ))}
          </Select>
          {createError && <Alert severity="error">{createError}</Alert>}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>ביטול</Button>
          <Button
            variant="contained"
            onClick={handleCreate}
            disabled={!name.trim() || !email.trim() || password.length < 8}
          >
            צור משתמש
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
