import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function CreerDossier() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    nom: "",
    espece: "",
    date_naissance: "",
    sexe: "MALE",
    proprietaire: "",
    numero_telephone: "",
    courriel: ""
  });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        proprietaire: {
          nom: form.proprietaire,
          telephone: form.numero_telephone,
          courriel: form.courriel
        },
        patient: {
          nom: form.nom,
          espece: form.espece,
          date_naissance: form.date_naissance,
          sexe: form.sexe
        }
      };

      const res = await fetch("http://127.0.0.1:8000/api/dossier/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (res.ok) {
        alert("Dossier créé — " + JSON.stringify(data));
        setForm({ nom: "", espece: "", date_naissance: "", sexe: "MALE", proprietaire: "", numero_telephone: "", courriel: "" });
      } else {
        alert(data.error || "Erreur lors de la création du dossier");
      }
    } catch (err) {
      console.error(err);
      alert("Erreur lors de la création du dossier");
    }
  };

  return (
    <div className="container">
      <h2>Créer un dossier médical</h2>
      <form onSubmit={handleSubmit} className="form">
        <input name="nom" placeholder="Nom de l'animal" value={form.nom} onChange={handleChange} required />
        <input name="espece" placeholder="Espèce" value={form.espece} onChange={handleChange} required />
        <input type="date" name="date_naissance" placeholder="Date de naissance" value={form.date_naissance} onChange={handleChange} required />
        <input name="proprietaire" placeholder="Nom du propriétaire" value={form.proprietaire} onChange={handleChange} required />
        <input name="numero_telephone" placeholder="Numéro de téléphone" value={form.numero_telephone} onChange={handleChange} required />
        <input name="courriel" placeholder="Courriel" value={form.courriel} onChange={handleChange} required />


        <label>
          Sexe:
          <select name="sexe" value={form.sexe} onChange={handleChange} required>
            <option value="MALE">Mâle</option>
            <option value="FEMELLE">Femelle</option>
          </select>
        </label>
        <button type="submit">Créer</button>
        <button className="btn" onClick={() => navigate('/')}>Accueil</button>
      </form>
    </div>
  );
}

export default CreerDossier;
