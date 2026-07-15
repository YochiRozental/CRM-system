import { useEffect, useState } from "react";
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
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import {
  getProperty,
  getPropertyLinks,
  PROPERTY_RELATION_LABELS,
  type PropertyRead,
  type PartyPropertyLinkReadItem,
} from "../api/mod002";

export default function PropertyDetailPage() {
  const { propertyId } = useParams<{ propertyId: string }>();
  const navigate = useNavigate();
  const [property, setProperty] = useState<PropertyRead | null>(null);
  const [links, setLinks] = useState<PartyPropertyLinkReadItem[]>([]);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (!propertyId) return;
    getProperty(propertyId)
      .then(setProperty)
      .catch(() => setError(true));
    getPropertyLinks(propertyId)
      .then(setLinks)
      .catch(() => {});
  }, [propertyId]);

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
              <Typography variant="h5" sx={{ fontWeight: 700 }}>
                {property.name ?? "נכס ללא שם"}
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Stack spacing={0.5}>
                <Typography>גוש/חלקה: {property.gush ?? "—"} / {property.helka ?? "—"}</Typography>
                <Typography>עיר: {property.city ?? "—"}</Typography>
                <Typography>כתובת: {property.address ?? "—"}</Typography>
                <Typography>רשות: {property.authority ?? "—"}</Typography>
              </Stack>
            </Paper>

            <Paper sx={{ p: 3 }}>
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
          </>
        )}
      </Container>
    </Box>
  );
}
