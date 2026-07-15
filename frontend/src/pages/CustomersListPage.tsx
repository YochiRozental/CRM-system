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
import { listCustomers, type CustomerListItem } from "../api/mod002";

export default function CustomersListPage() {
  const [customers, setCustomers] = useState<CustomerListItem[] | null>(null);
  const [error, setError] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    listCustomers()
      .then(setCustomers)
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
            לקוחות
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת הלקוחות</Typography>
            </Box>
          )}
          {!error && customers === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {customers && customers.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">
                אין עדיין לקוחות. לקוח נוצר כשליד מומר (ראו מודול הלידים).
              </Typography>
            </Box>
          )}
          {customers && customers.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>שם</TableCell>
                  <TableCell>סוג</TableCell>
                  <TableCell>טלפון</TableCell>
                  <TableCell>עיר</TableCell>
                  <TableCell>תפקידים פעילים</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {customers.map((c) => (
                  <TableRow
                    key={c.party.id}
                    hover
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/customers/${c.party.id}`)}
                  >
                    <TableCell>{c.party.display_name}</TableCell>
                    <TableCell>{c.party.party_type === "organization" ? "ארגון" : "אדם פרטי"}</TableCell>
                    <TableCell>{c.party.phone_raw ?? "—"}</TableCell>
                    <TableCell>{c.party.city ?? "—"}</TableCell>
                    <TableCell>
                      {c.active_roles.map((role) => (
                        <Chip key={role} size="small" label={role} sx={{ ml: 0.5 }} />
                      ))}
                    </TableCell>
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
