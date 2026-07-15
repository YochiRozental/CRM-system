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
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { getCustomer, type CustomerDetail } from "../api/mod002";

export default function CustomerDetailPage() {
  const { partyId } = useParams<{ partyId: string }>();
  const navigate = useNavigate();
  const [detail, setDetail] = useState<CustomerDetail | null>(null);
  const [error, setError] = useState(false);

  const load = useCallback(() => {
    if (!partyId) return;
    getCustomer(partyId)
      .then(setDetail)
      .catch(() => setError(true));
  }, [partyId]);

  useEffect(() => {
    load();
  }, [load]);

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

            <Paper sx={{ p: 3 }}>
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
          </>
        )}
      </Container>
    </Box>
  );
}
