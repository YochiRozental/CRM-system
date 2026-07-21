import { CacheProvider } from "@emotion/react";
import { ThemeProvider, CssBaseline } from "@mui/material";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { rtlCache } from "./theme";
import { theme } from "./theme";
import Layout from "./components/Layout";
import LoginPage from "./pages/LoginPage";
import WorkBoardPage from "./pages/WorkBoardPage";
import LeadsListPage from "./pages/LeadsListPage";
import LeadCreatePage from "./pages/LeadCreatePage";
import LeadDetailPage from "./pages/LeadDetailPage";
import CustomersListPage from "./pages/CustomersListPage";
import CustomerDetailPage from "./pages/CustomerDetailPage";
import OrganizationsListPage from "./pages/OrganizationsListPage";
import OrganizationDetailPage from "./pages/OrganizationDetailPage";
import PropertiesListPage from "./pages/PropertiesListPage";
import PropertyDetailPage from "./pages/PropertyDetailPage";
import ProjectsListPage from "./pages/ProjectsListPage";
import ProjectDetailPage from "./pages/ProjectDetailPage";
import BillingPage from "./pages/BillingPage";
import TaskTemplatesPage from "./pages/TaskTemplatesPage";
import UsersManagementPage from "./pages/UsersManagementPage";

export default function App() {
  return (
    <CacheProvider value={rtlCache}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route element={<Layout />}>
              <Route path="/" element={<WorkBoardPage />} />
              <Route path="/leads" element={<LeadsListPage />} />
              <Route path="/leads/new" element={<LeadCreatePage />} />
              <Route path="/leads/:leadId" element={<LeadDetailPage />} />
              <Route path="/customers" element={<CustomersListPage />} />
              <Route path="/customers/:partyId" element={<CustomerDetailPage />} />
              <Route path="/organizations" element={<OrganizationsListPage />} />
              <Route path="/organizations/:partyId" element={<OrganizationDetailPage />} />
              <Route path="/properties" element={<PropertiesListPage />} />
              <Route path="/properties/:propertyId" element={<PropertyDetailPage />} />
              <Route path="/projects" element={<ProjectsListPage />} />
              <Route path="/projects/:projectId" element={<ProjectDetailPage />} />
              <Route path="/billing" element={<BillingPage />} />
              <Route path="/task-templates" element={<TaskTemplatesPage />} />
              <Route path="/users" element={<UsersManagementPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </ThemeProvider>
    </CacheProvider>
  );
}
