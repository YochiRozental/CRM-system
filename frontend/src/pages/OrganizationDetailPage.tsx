import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { AppBar, Toolbar, Typography, Box, Container, Paper, IconButton, Stack, Divider } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { getOrganization, type OrganizationRead } from "../api/mod002";

export default function OrganizationDetailPage() {
  const { partyId } = useParams<{ partyId: string }>();
  const navigate = useNavigate();
  const [org, setOrg] = useState<OrganizationRead | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (!partyId) return;
    getOrganization(partyId)
      .then(setOrg)
      .catch(() => setError(true));
  }, [partyId]);

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/organizations")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            כרטיס ארגון
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        {error && <Typography color="error">שגיאה בטעינת הארגון</Typography>}
        {!org && !error && <Typography color="text.secondary">טוען...</Typography>}
        {org && (
          <Paper sx={{ p: 3 }}>
            <Typography variant="h5" sx={{ fontWeight: 700 }}>
              {org.legal_name}
            </Typography>
            {org.trade_name && <Typography color="text.secondary">שם מסחרי: {org.trade_name}</Typography>}
            <Divider sx={{ my: 2 }} />
            <Stack spacing={0.5}>
              <Typography>ח.פ: {org.company_number ?? "—"}</Typography>
              <Typography>עיר: {org.party.city ?? "—"}</Typography>
              <Typography>טלפון: {org.party.phone_raw ?? "—"}</Typography>
              <Typography>דוא״ל: {org.party.email_raw ?? "—"}</Typography>
            </Stack>
          </Paper>
        )}
      </Container>
    </Box>
  );
}
