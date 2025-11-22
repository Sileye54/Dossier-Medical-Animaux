import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function ModifierDossier() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [form, setForm] = useState({
    nom: "",
    espece: "",
    date_naissance: "",
    sexe: "",
    proprietaire: { nom: "", telephone: "", courriel: "" },
  });

  useEffect(() => {
    async function load() {
      setError(null);
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/dossier/${id}/`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Erreur");
        const d = data.dossier;
        setForm({
          nom: d.nom || "",
          espece: d.espece || "",
          date_naissance: "",
          sexe: d.sexe || "",
          proprietaire: { nom: d.proprietaire || "", telephone: d.numero_telephone || "", courriel: d.courriel || "" },
        });
      } catch (err) {
        setError(String(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name.startsWith("prop_")) {
      setForm((f) => ({ ...f, proprietaire: { ...f.proprietaire, [name.replace("prop_", "")]: value } }));
    } else {
      setForm((f) => ({ ...f, [name]: value }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const payload = {
        nom: form.nom,
        espece: form.espece,
        date_naissance: form.date_naissance || undefined,
        sexe: form.sexe,
        proprietaire: form.proprietaire,
      };
      const res = await fetch(`http://127.0.0.1:8000/api/dossier/${id}/`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Erreur lors de la mise à jour");
      setSuccess(true);
    } catch (err) {
      setError(String(err));
    }
  };

  if (loading) return <div className="container"><p>Chargement...</p></div>;

  return (
    <div className="container">
      <h2>Modifier le dossier</h2>
      <div style={{ marginBottom: 10 }}>
        <button className="btn" onClick={() => navigate('/')}>Accueil</button>
      </div>
      {error && <p style={{ color: "red" }}>{error}</p>}
      {success && (
        <div style={{ marginBottom: 12 }}>
          <p style={{ color: 'green', fontWeight: 600 }}>Le dossier a été mis à jour avec succès.</p>
          <div style={{ display: 'flex', gap: 8, justifyContent: 'center' }}>
            <button className="btn" onClick={() => navigate('/')}>Accueil</button>
            <button className="btn" onClick={() => navigate(`/dossier/${id}`)}>Voir le dossier</button>
          </div>
        </div>
      )}
      <form onSubmit={handleSubmit} className="form">
        <input name="nom" placeholder="Nom de l'animal" value={form.nom} onChange={handleChange} required />
        <input name="espece" placeholder="Espèce" value={form.espece} onChange={handleChange} required />
        <input type="date" name="date_naissance" placeholder="Date de naissance" value={form.date_naissance} onChange={handleChange} />
        <label>
          Sexe:
          <select name="sexe" value={form.sexe} onChange={handleChange} required>
            <option value="MALE">Mâle</option>
            <option value="FEMELLE">Femelle</option>
          </select>
        </label>

        <h4>Propriétaire</h4>
        <input name="prop_nom" placeholder="Nom du propriétaire" value={form.proprietaire.nom} onChange={handleChange} required />
        <input name="prop_telephone" placeholder="Téléphone" value={form.proprietaire.telephone} onChange={handleChange} />
        <input name="prop_courriel" placeholder="Courriel" value={form.proprietaire.courriel} onChange={handleChange} />

        <button type="submit">Enregistrer</button>
      </form>
    </div>
  );
}

export default ModifierDossier;
