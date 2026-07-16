import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Container,
  Paper,
  Button,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  Chip,
  IconButton,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { listLeads, LEAD_STATUS_LABELS, type LeadRead } from "../api/leads";

function statusColor(status: string): "default" | "success" | "warning" | "error" | "info" {
  if (status === "signed") return "success";
  if (status === "rejected" || status === "not_relevant") return "error";
  if (status === "new") return "info";
  return "warning";
}

export default function LeadsListPage() {
  const [leads, setLeads] = useState<LeadRead[] | null>(null);
  const [error, setError] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    listLeads()
      .then(setLeads)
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
            לידים
          </Typography>
          <Button
            color="inherit"
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => navigate("/leads/new")}
          >
            ליד חדש
          </Button>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת הלידים</Typography>
            </Box>
          )}
          {!error && leads === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {leads && leads.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">אין עדיין לידים במערכת.</Typography>
            </Box>
          )}
          {leads && leads.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>שם</TableCell>
                  <TableCell>טלפון</TableCell>
                  <TableCell>מקור</TableCell>
                  <TableCell>אחראי</TableCell>
                  <TableCell>תזכורת</TableCell>
                  <TableCell>סטטוס</TableCell>
                  <TableCell>נוצר</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {leads.map((lead) => (
                  <TableRow
                    key={lead.id}
                    hover
                    sx={{ cursor: "pointer" }}
                    onClick={() => navigate(`/leads/${lead.id}`)}
                  >
                    <TableCell>{lead.party?.display_name ?? "—"}</TableCell>
                    <TableCell>{lead.party?.phone_raw ?? "—"}</TableCell>
                    <TableCell>{lead.source ?? "—"}</TableCell>
                    <TableCell>{lead.assigned_user_name ?? "—"}</TableCell>
                    <TableCell>
                      {lead.reminder_date
                        ? new Date(lead.reminder_date).toLocaleDateString("he-IL")
                        : "—"}
                    </TableCell>
                    <TableCell>
                      <Chip
                        size="small"
                        label={LEAD_STATUS_LABELS[lead.status]}
                        color={statusColor(lead.status)}
                      />
                    </TableCell>
                    <TableCell>{new Date(lead.created_at).toLocaleDateString("he-IL")}</TableCell>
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
