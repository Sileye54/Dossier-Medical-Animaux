import React, { useState } from "react";

function CreerDossier() {
  const [form, setForm] = useState({
    nom: "",
    espece: "",
    dateNaissance: "",
    proprietaire: "",
    sexe: "MALE"
  });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/api/creer_dossier/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });
      const data = await res.json();
      if (res.ok) {
        alert(data.message || "Dossier créé");
        setForm({ nom: "", espece: "", dateNaissance: "", proprietaire: "", sexe: "MALE" });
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
        <input name="nom" placeholder="Nom" value={form.nom} onChange={handleChange} required />
        <input name="espece" placeholder="Espèce" value={form.espece} onChange={handleChange} required />
        <input name="dateNaissance" type="date" placeholder="Date de naissance" value={form.dateNaissance} onChange={handleChange} required />
        <input name="proprietaire" placeholder="Propriétaire" value={form.proprietaire} onChange={handleChange} required />
        <label>
          Sexe:
          <select name="sexe" value={form.sexe} onChange={handleChange}>
            <option value="MALE">Mâle</option>
            <option value="FEMELLE">Femelle</option>
          </select>
        </label>
        <button type="submit">Créer</button>
      </form>
    </div>
  );
}

export default CreerDossier;
