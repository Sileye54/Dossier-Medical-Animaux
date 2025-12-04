import React, { useEffect, useState } from "react";
import { Container, Row, Col, Card, Form, Button, Badge, Table, Alert, Spinner } from "react-bootstrap";
import { UserPlus, Trash, CheckCircle2, XCircle, RefreshCw } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";
import { useAuth } from "../context/AuthContext";

const roles = [
  { value: "ADMIN", label: "Administrateur" },
  { value: "VETO", label: "Vétérinaire" },
  { value: "ASSISTANT", label: "Assistant vétérinaire" },
];

function AdminUtilisateurs() {
  const { authFetch } = useAuth();
  const [users, setUsers] = useState([]);
  const [form, setForm] = useState({ nom: "", email: "", role: "VETO", username: "" });
  const [status, setStatus] = useState({ type: null, message: "" });
  const [generated, setGenerated] = useState(null);
  const [loading, setLoading] = useState(true);

  const resetForm = () => {
    setForm({ nom: "", email: "", role: "VETO", username: "" });
  };

  const generateUsername = (nom, email, existing) => {
    const base = (email?.split("@")[0] || nom || "user")
      .toLowerCase()
      .replace(/[^a-z0-9]/g, "")
      .slice(0, 10);
    let candidate = base || "user";
    let suffix = 1;
    const usernames = new Set(existing.map((u) => u.username));
    while (usernames.has(candidate)) {
      candidate = `${base}${suffix}`;
      suffix += 1;
    }
    return candidate;
  };

  const generatePassword = () => {
    const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789!@#$%";
    let pwd = "";
    for (let i = 0; i < 10; i += 1) {
      pwd += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return pwd;
  };

  const normalizeUser = (u) => {
    const roleCode = (u.roles && u.roles[0]) ? u.roles[0] : "ASSISTANT";
    return {
      id: u.id,
      nom: u.first_name || u.username,
      email: u.email,
      username: u.username,
      role: roleCode,
      mustChangePassword: Boolean(u.must_change_password || u.mustChangePassword),
      tempPassword: u.temporary_password || "",
    };
  };

  const loadUsers = async () => {
    setLoading(true);
    setStatus({ type: null, message: "" });
    try {
      const res = await authFetch("http://127.0.0.1:8000/api/admin/users/");
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Impossible de charger les utilisateurs");
      setUsers((data.results || []).map(normalizeUser));
    } catch (err) {
      setStatus({ type: "danger", message: String(err.message || err) });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSubmit = async (e) => {
    e.preventDefault();
    setStatus({ type: null, message: "" });
    setGenerated(null);
    if (!form.nom.trim() || !form.email.trim()) {
      setStatus({ type: "danger", message: "Nom et email sont requis." });
      return;
    }
    const username = form.username || generateUsername(form.nom, form.email, users);
    const tempPassword = generatePassword();
    try {
      const res = await authFetch("http://127.0.0.1:8000/api/admin/users/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username,
          email: form.email,
          password: tempPassword,
          role: form.role,
          must_change_password: true,
          nom: form.nom,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Impossible de créer l'utilisateur");
      setUsers((prev) => [...prev, normalizeUser(data)]);
      setStatus({ type: "success", message: "Utilisateur créé et enregistré en base." });
      setGenerated({ username, tempPassword });
      resetForm();
    } catch (err) {
      setStatus({ type: "danger", message: String(err.message || err) });
    }
  };

  const handleDelete = async (id) => {
    setStatus({ type: null, message: "" });
    try {
      const res = await authFetch(`http://127.0.0.1:8000/api/admin/users/${id}/`, { method: "DELETE" });
      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || "Impossible de supprimer l'utilisateur");
      }
      setUsers((prev) => prev.filter((u) => u.id !== id));
      setStatus({ type: "success", message: "Utilisateur supprimé." });
    } catch (err) {
      setStatus({ type: "danger", message: String(err.message || err) });
    }
  };

  const resetPassword = async (id) => {
    setStatus({ type: null, message: "" });
    const tempPassword = generatePassword();
    try {
      const res = await authFetch(`http://127.0.0.1:8000/api/admin/users/${id}/`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: tempPassword, must_change_password: true }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Impossible de réinitialiser le mot de passe");
      const normalized = normalizeUser({ ...data, temporary_password: tempPassword });
      setUsers((prev) => prev.map((u) => (u.id === id ? normalized : u)));
      const u = users.find((x) => x.id === id);
      setStatus({ type: "success", message: `Mot de passe temporaire généré pour ${u?.username || "l'utilisateur"}.` });
      setGenerated({ username: u?.username, tempPassword });
    } catch (err) {
      setStatus({ type: "danger", message: String(err.message || err) });
    }
  };

  const markChanged = async (id) => {
    setStatus({ type: null, message: "" });
    try {
      const res = await authFetch(`http://127.0.0.1:8000/api/admin/users/${id}/`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ must_change_password: false }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Impossible de mettre à jour le statut");
      setUsers((prev) =>
        prev.map((u) => (u.id === id ? normalizeUser(data) : u))
      );
      setStatus({ type: "success", message: "Statut de changement de mot de passe mis à jour." });
    } catch (err) {
      setStatus({ type: "danger", message: String(err.message || err) });
    }
  };

  return (
    <>
      <Header />
      <Container className="py-4">
        <div className="d-flex align-items-center gap-2 mb-3">
          <h3 className="mb-0">Administration des comptes</h3>
        </div>

        {status.type && (
          <Alert variant={status.type === "success" ? "success" : "danger"} onClose={() => setStatus({ type: null, message: "" })} dismissible>
            {status.type === "success" ? <CheckCircle2 className="me-2" /> : <XCircle className="me-2" />}
            {status.message}
            {generated && (
              <div className="mt-2">
                <div><strong>Identifiant :</strong> {generated.username}</div>
                <div><strong>Mot de passe temporaire :</strong> {generated.tempPassword}</div>
                <small className="text-muted">À remettre à l’utilisateur (changement obligatoire à la 1re connexion).</small>
              </div>
            )}
          </Alert>
        )}

        <Row className="g-4">
          <Col lg={5}>
            <Card className="shadow-sm border-0">
              <Card.Body>
                <div className="d-flex align-items-center gap-2 mb-3">
                  <UserPlus size={20} />
                  <h5 className="mb-0">Ajouter un compte</h5>
                  <Badge bg="info" className="ms-auto">Nouveau</Badge>
                </div>
                <Form onSubmit={handleSubmit}>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold">Identifiant (optionnel)</Form.Label>
                    <Form.Control
                      type="text"
                      name="username"
                      placeholder="Laisser vide pour générer automatiquement"
                      value={form.username}
                      onChange={(e) => setForm({ ...form, username: e.target.value })}
                    />
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold">Nom complet</Form.Label>
                    <Form.Control
                      type="text"
                      name="nom"
                      placeholder="Nom Prénom"
                      value={form.nom}
                      onChange={(e) => setForm({ ...form, nom: e.target.value })}
                      required
                    />
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold">Email</Form.Label>
                    <Form.Control
                      type="email"
                      name="email"
                      placeholder="prenom@domaine.com"
                      value={form.email}
                      onChange={(e) => setForm({ ...form, email: e.target.value })}
                      required
                    />
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label className="fw-bold">Rôle</Form.Label>
                    <Form.Select
                      value={form.role}
                      onChange={(e) => setForm({ ...form, role: e.target.value })}
                    >
                      {roles.map((r) => (
                        <option key={r.value} value={r.value}>{r.label}</option>
                      ))}
                    </Form.Select>
                  </Form.Group>
                  <div className="d-flex gap-2">
                    <Button type="submit" variant="primary" className="d-flex align-items-center gap-2">
                      <CheckCircle2 size={16} />
                      Ajouter
                    </Button>
                    <Button variant="outline-secondary" onClick={resetForm}>
                      Réinitialiser
                    </Button>
                  </div>
                </Form>
              </Card.Body>
            </Card>
          </Col>

          <Col lg={7}>
            <Card className="shadow-sm border-0">
              <Card.Body>
                <div className="d-flex align-items-center justify-content-between mb-3">
                  <h5 className="mb-0">Comptes existants</h5>
                  <Badge bg="light" text="dark">{users.length} compte(s)</Badge>
                </div>
                {loading ? (
                  <div className="text-center py-4">
                    <Spinner animation="border" />
                  </div>
                ) : (
                <Table hover responsive className="align-middle">
                  <thead>
                    <tr>
                      <th>Nom</th>
                      <th>Email</th>
                      <th>Identifiant</th>
                      <th>Rôle</th>
                      <th>Mot de passe</th>
                      <th className="text-end">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td>{u.nom || "—"}</td>
                        <td>{u.email}</td>
                        <td>{u.username || "—"}</td>
                        <td>
                          <Badge bg={u.role === "ADMIN" ? "danger" : u.role === "VETO" ? "primary" : "success"}>
                            {roles.find((r) => r.value === u.role)?.label || u.role}
                          </Badge>
                        </td>
                        <td>
                          <Badge bg={u.mustChangePassword ? "warning" : "light"} text={u.mustChangePassword ? "dark" : "muted"}>
                            {u.mustChangePassword ? "Doit changer" : "À jour"}
                          </Badge>
                          {u.tempPassword && (
                            <div className="text-muted small">Temp: {u.tempPassword}</div>
                          )}
                        </td>
                        <td className="text-end">
                          <Button variant="outline-secondary" size="sm" className="me-2" onClick={() => resetPassword(u.id)}>
                            <RefreshCw size={14} />
                          </Button>
                          <Button variant="outline-success" size="sm" className="me-2" onClick={() => markChanged(u.id)} disabled={!u.mustChangePassword}>
                            <CheckCircle2 size={14} />
                          </Button>
                          <Button variant="outline-danger" size="sm" onClick={() => handleDelete(u.id)}>
                            <Trash size={14} />
                          </Button>
                        </td>
                      </tr>
                    ))}
                    {users.length === 0 && (
                      <tr>
                        <td colSpan={6} className="text-center text-muted py-4">
                          Aucun compte pour le moment.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </Table>
                )}
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  );
}

export default AdminUtilisateurs;
