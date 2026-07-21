import { useEffect, useState } from "react";
import { Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Box,
  Drawer,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Typography,
  Divider,
  Avatar,
  Stack,
  IconButton,
  Tooltip,
} from "@mui/material";
import CalendarMonthIcon from "@mui/icons-material/CalendarMonth";
import PersonSearchIcon from "@mui/icons-material/PersonSearch";
import PeopleIcon from "@mui/icons-material/People";
import ApartmentIcon from "@mui/icons-material/Apartment";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import WorkIcon from "@mui/icons-material/Work";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";
import ChecklistIcon from "@mui/icons-material/Checklist";
import ManageAccountsIcon from "@mui/icons-material/ManageAccounts";
import LogoutIcon from "@mui/icons-material/Logout";
import { fetchCurrentUser, clearTokens, type CurrentUser } from "../api/client";

const SIDEBAR_WIDTH = 224;

const NAV_ITEMS = [
  { path: "/", label: "לוח עבודה", icon: <CalendarMonthIcon />, managerOnly: false },
  { path: "/leads", label: "לידים", icon: <PersonSearchIcon />, managerOnly: false },
  { path: "/customers", label: "לקוחות", icon: <PeopleIcon />, managerOnly: false },
  { path: "/organizations", label: "ארגונים", icon: <ApartmentIcon />, managerOnly: false },
  { path: "/properties", label: "נכסים", icon: <HomeWorkIcon />, managerOnly: false },
  { path: "/projects", label: "פרויקטים", icon: <WorkIcon />, managerOnly: false },
  { path: "/billing", label: "גבייה", icon: <ReceiptLongIcon />, managerOnly: false },
  { path: "/task-templates", label: "תבניות משימות", icon: <ChecklistIcon />, managerOnly: false },
  { path: "/users", label: "ניהול משתמשים", icon: <ManageAccountsIcon />, managerOnly: true },
];

function isActive(currentPath: string, itemPath: string): boolean {
  if (itemPath === "/") return currentPath === "/";
  return currentPath === itemPath || currentPath.startsWith(itemPath + "/");
}

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [user, setUser] = useState<CurrentUser | null>(null);

  useEffect(() => {
    fetchCurrentUser()
      .then(setUser)
      .catch(() => navigate("/login"));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function handleLogout() {
    clearTokens();
    navigate("/login");
  }

  return (
    <Box sx={{ display: "flex", minHeight: "100vh" }}>
      <Drawer
        variant="permanent"
        anchor="left"
        sx={{
          width: SIDEBAR_WIDTH,
          flexShrink: 0,
          "& .MuiDrawer-paper": {
            width: SIDEBAR_WIDTH,
            boxSizing: "border-box",
            bgcolor: "primary.main",
            color: "primary.contrastText",
            border: "none",
          },
        }}
      >
        <Box sx={{ p: 2 }}>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            ARION
          </Typography>
          <Typography variant="caption" sx={{ opacity: 0.8 }}>
            Office Operating System
          </Typography>
        </Box>

        <Divider sx={{ borderColor: "rgba(255,255,255,0.15)" }} />

        <List sx={{ flexGrow: 1, py: 1 }}>
          {NAV_ITEMS.filter((item) => !item.managerOnly || user?.can_manage_users).map((item) => {
            const active = isActive(location.pathname, item.path);
            return (
              <ListItemButton
                key={item.path}
                selected={active}
                onClick={() => navigate(item.path)}
                sx={{
                  mx: 1,
                  mb: 0.5,
                  borderRadius: 1.5,
                  color: "inherit",
                  "&.Mui-selected": {
                    bgcolor: "rgba(255,255,255,0.16)",
                  },
                  "&.Mui-selected:hover": {
                    bgcolor: "rgba(255,255,255,0.22)",
                  },
                  "&:hover": {
                    bgcolor: "rgba(255,255,255,0.08)",
                  },
                }}
              >
                <ListItemIcon sx={{ color: "inherit", minWidth: 40 }}>{item.icon}</ListItemIcon>
                <ListItemText primary={item.label} />
              </ListItemButton>
            );
          })}
        </List>

        <Divider sx={{ borderColor: "rgba(255,255,255,0.15)" }} />

        <Box sx={{ p: 2 }}>
          <Stack direction="row" sx={{ alignItems: "center", justifyContent: "space-between" }}>
            <Stack direction="row" spacing={1} sx={{ alignItems: "center", minWidth: 0 }}>
              <Avatar sx={{ width: 32, height: 32, bgcolor: "secondary.main", fontSize: 14 }}>
                {user?.name?.charAt(0) ?? "?"}
              </Avatar>
              <Box sx={{ minWidth: 0 }}>
                <Typography variant="body2" noWrap sx={{ maxWidth: 110 }}>
                  {user?.name ?? "..."}
                </Typography>
                {user?.role_name && (
                  <Typography variant="caption" sx={{ opacity: 0.7 }}>
                    {user.role_name}
                  </Typography>
                )}
              </Box>
            </Stack>
            <Tooltip title="התנתקות">
              <IconButton size="small" onClick={handleLogout} sx={{ color: "inherit" }}>
                <LogoutIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          </Stack>
        </Box>
      </Drawer>

      <Box component="main" sx={{ flexGrow: 1, minWidth: 0, bgcolor: "background.default" }}>
        <Outlet />
      </Box>
    </Box>
  );
}
