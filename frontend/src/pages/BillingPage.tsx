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
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import CheckIcon from "@mui/icons-material/Check";
import {
  createPayment,
  listPayments,
  markPaymentPaid,
  PAYMENT_STATUS_LABELS,
  type PaymentRead,
} from "../api/payments";
import { listProjects, type ProjectRead } from "../api/mod003";

function formatAmount(amount: number): string {
  return amount.toLocaleString("he-IL", { style: "currency", currency: "ILS" });
}

function statusChip(payment: PaymentRead) {
  if (payment.status === "paid") {
    return <Chip size="small" label={PAYMENT_STATUS_LABELS.paid} color="success" />;
  }
  if (payment.is_overdue) {
    return <Chip size="small" label="באיחור" color="error" />;
  }
  return <Chip size="small" label={PAYMENT_STATUS_LABELS.open} color="warning" />;
}

export default function BillingPage() {
  const navigate = useNavigate();
  const [payments, setPayments] = useState<PaymentRead[] | null>(null);
  const [error, setError] = useState(false);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [projects, setProjects] = useState<ProjectRead[]>([]);
  const [projectId, setProjectId] = useState("");
  const [amount, setAmount] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [invoiceNumber, setInvoiceNumber] = useState("");
  const [note, setNote] = useState("");

  function load() {
    listPayments()
      .then(setPayments)
      .catch(() => setError(true));
  }

  useEffect(() => {
    load();
  }, []);

  async function openDialog() {
    setProjectId("");
    setAmount("");
    setDueDate("");
    setInvoiceNumber("");
    setNote("");
    setDialogOpen(true);
    setProjects(await listProjects());
  }

  async function handleCreate() {
    if (!projectId || !amount || !dueDate) return;
    await createPayment({
      project_id: projectId,
      amount: Number(amount),
      due_date: dueDate,
      invoice_number: invoiceNumber || undefined,
      note: note || undefined,
    });
    setDialogOpen(false);
    load();
  }

  async function handleMarkPaid(paymentId: string) {
    await markPaymentPaid(paymentId);
    load();
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => navigate("/")} sx={{ ml: 1 }}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
            גבייה
          </Typography>
          <Button color="inherit" variant="outlined" startIcon={<AddIcon />} onClick={openDialog}>
            תשלום חדש
          </Button>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4 }}>
        <Paper>
          {error && (
            <Box sx={{ p: 3 }}>
              <Typography color="error">שגיאה בטעינת נתוני הגבייה</Typography>
            </Box>
          )}
          {!error && payments === null && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">טוען...</Typography>
            </Box>
          )}
          {payments && payments.length === 0 && (
            <Box sx={{ p: 3 }}>
              <Typography color="text.secondary">אין עדיין תשלומים במערכת.</Typography>
            </Box>
          )}
          {payments && payments.length > 0 && (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>פרויקט</TableCell>
                  <TableCell>סכום</TableCell>
                  <TableCell>תאריך יעד</TableCell>
                  <TableCell>אסמכתא / חשבונית</TableCell>
                  <TableCell>סטטוס</TableCell>
                  <TableCell />
                </TableRow>
              </TableHead>
              <TableBody>
                {payments.map((payment) => (
                  <TableRow key={payment.id} hover>
                    <TableCell>{payment.project_name ?? "—"}</TableCell>
                    <TableCell>{formatAmount(payment.amount)}</TableCell>
                    <TableCell>{new Date(payment.due_date).toLocaleDateString("he-IL")}</TableCell>
                    <TableCell>{payment.invoice_number ?? "—"}</TableCell>
                    <TableCell>{statusChip(payment)}</TableCell>
                    <TableCell align="left">
                      {payment.status === "open" && (
                        <Button
                          size="small"
                          startIcon={<CheckIcon />}
                          onClick={() => handleMarkPaid(payment.id)}
                        >
                          סמן כשולם
                        </Button>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </Paper>
      </Container>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>תשלום חדש</DialogTitle>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
          <Select displayEmpty fullWidth value={projectId} onChange={(e) => setProjectId(e.target.value)}>
            <MenuItem value="">
              <em>בחר פרויקט...</em>
            </MenuItem>
            {projects.map((p) => (
              <MenuItem key={p.id} value={p.id}>
                {p.name}
              </MenuItem>
            ))}
          </Select>
          <TextField
            label="סכום"
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            fullWidth
          />
          <TextField
            label="תאריך יעד"
            type="date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
            fullWidth
            slotProps={{ inputLabel: { shrink: true } }}
          />
          <TextField
            label="אסמכתא / מספר חשבונית (אופציונלי)"
            value={invoiceNumber}
            onChange={(e) => setInvoiceNumber(e.target.value)}
            fullWidth
          />
          <TextField
            label="הערה (אופציונלי)"
            value={note}
            onChange={(e) => setNote(e.target.value)}
            fullWidth
            multiline
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>ביטול</Button>
          <Button variant="contained" onClick={handleCreate} disabled={!projectId || !amount || !dueDate}>
            שמור
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
