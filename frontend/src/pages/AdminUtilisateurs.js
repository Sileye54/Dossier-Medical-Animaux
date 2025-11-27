import React, { useMemo, useState } from "react";
import { Container, Row, Col, Card, Form, Button, Badge, Table, Alert } from "react-bootstrap";
import { Shield, UserPlus, Trash, Edit2, CheckCircle2, XCircle, RefreshCw } from "lucide-react";
import Header from "../components/Header";
import "bootstrap/dist/css/bootstrap.min.css";

const roles = [
  { value: "admin", label: "Administrateur" },
  { value: "vet", label: "Vétérinaire" },
  { value: "assistant", label: "Assistant vétérinaire" },
];

function AdminUtilisateurs() {
  const [users, setUsers] = useState([
    { id: 1, nom: "Admin principal", email: "admin@dosmedan.com", role: "admin", username: "admin", mustChangePassword: false, tempPassword: "" },
    { id: 2, nom: "Dr. Martin", email: "martin@dosmedan.com", role: "vet", username: "martin", mustChangePassword: true, tempPassword: "Temp123!" },
    { id: 3, nom: "Assist. Lea", email: "lea@dosmedan.com", role: "assistant", username: "lea", mustChangePassword: true, tempPassword: "Temp456!" },
  ]);
  const [form, setForm] = useState({ id: null, nom: "", email: "", role: "vet", username: "" });
  const [status, setStatus] = useState({ type: null, message: "" });
  const [generated, setGenerated] = useState(null);

  const isEdit = useMemo(() => form.id !== null, [form.id]);

  const resetForm = () => {
    setForm({ id: null, nom: "", email: "", role: "vet", username: "" });
    setGenerated(null);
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

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.nom.trim() || !form.email.trim()) {
      setStatus({ type: "danger", message: "Nom et email sont requis." });
      return;
    }
    if (isEdit) {
      setUsers((prev) => prev.map((u) => (u.id === form.id ? { ...u, ...form } : u)));
      setStatus({ type: "success", message: "Utilisateur mis à jour (stocké côté frontend)." });
      setGenerated(null);
    } else {
      const nextId = Math.max(...users.map((u) => u.id), 0) + 1;
      const username = form.username || generateUsername(form.nom, form.email, users);
      const tempPassword = generatePassword();
      const newUser = {
        ...form,
        id: nextId,
        username,
        tempPassword,
        mustChangePassword: true,
      };
      setUsers((prev) => [...prev, newUser]);
      setStatus({ type: "success", message: "Utilisateur ajouté (stocké côté frontend)." });
      setGenerated({ username, tempPassword });
    }
    resetForm();
  };

  const handleEdit = (user) => {
    setForm({ ...user });
    setStatus({ type: null, message: "" });
    setGenerated(null);
  };

  const handleDelete = (id) => {
    setUsers((prev) => prev.filter((u) => u.id !== id));
    if (form.id === id) resetForm();
    setStatus({ type: "success", message: "Utilisateur supprimé (stocké côté frontend)." });
  };

  const resetPassword = (id) => {
    const tempPassword = generatePassword();
    setUsers((prev) =>
      prev.map((u) =>
        u.id === id ? { ...u, tempPassword, mustChangePassword: true } : u
      )
    );
    const u = users.find((x) => x.id === id);
    setStatus({ type: "success", message: `Mot de passe réinitialisé pour ${u?.nom || "l'utilisateur"}.` });
    setGenerated({ username: u?.username, tempPassword });
  };

  const markChanged = (id) => {
    setUsers((prev) =>
      prev.map((u) =>
        u.id === id ? { ...u, mustChangePassword: false, tempPassword: "" } : u
      )
    );
    setStatus({ type: "success", message: "Statut de changement de mot de passe mis à jour." });
    setGenerated(null);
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
                  <h5 className="mb-0">{isEdit ? "Modifier un compte" : "Ajouter un compte"}</h5>
                  <Badge bg="info" className="ms-auto">{isEdit ? "Edition" : "Nouveau"}</Badge>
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
                      {isEdit ? "Mettre à jour" : "Ajouter"}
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
                        <td>{u.nom}</td>
                        <td>{u.email}</td>
                        <td>{u.username || "—"}</td>
                        <td>
                          <Badge bg={u.role === "admin" ? "danger" : u.role === "vet" ? "primary" : "success"}>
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
                          <Button variant="outline-primary" size="sm" className="me-2" onClick={() => handleEdit(u)}>
                            <Edit2 size={14} />
                          </Button>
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
                        <td colSpan={4} className="text-center text-muted py-4">
                          Aucun compte. Ajoutez un utilisateur pour commencer.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </Table>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  );
}

export default AdminUtilisateurs;
