# Sprint Backlog – Sprint 1 : DOSMEDAN

**Projet :** Dossier Médical pour Animaux (DOSMEDAN)  
**Cours :** INM5151 – Génie logiciel : Conception  
**Durée du sprint :** 8 jours (J1 → J8)  
**Sprint Master :** Sileye Lamine
**Équipe :**  
- Sou Akinan — Backend Developer   
- Serigne Gningue — Backend Developer & Documentation 
- Sileye Lamine — Frontend Developer & Communication 

---

## Sprint Goal
Livrer les **bases fonctionnelles du système DOSMEDAN** :  
- Une première version du **backend** (création et consultation de dossiers).  
- Une première version de l’**interface frontend** pour la visualisation.  
- Les **documents de planification** (Product Backlog, Sprint Backlog, Rapport de Sprint).  

---

## User Stories et Tâches du Sprint 1

| # | Cas d’utilisation / User Story / Tâche | Responsable | Estimation (h) | Jours | Description |
|:-:|----------------------------------------|:-------------|:---------------|:------|:-------------|
| UC01 | **Créer un dossier médical (Backend)** | Sou Akinan | 16 h | J1–J4 | Développer le modèle `Owner` et `Animal`, le serializer imbriqué, la vue `POST /api/dossier/` et tester via DRF. |
| UC02 | **Rédiger le document Sprint Backlog (DOC)** | Sou Akinan | 4 h | J7–J8 | Rédiger le backlog détaillé du Sprint 1 et l’ajouter dans `docs/`. |
| UC03 | **Consulter un dossier médical (Backend)** | Serigne Gningue | 12 h | J3–J6 | Créer un endpoint `GET /api/dossier/<id>/` permettant de consulter les informations d’un dossier animal existant. |
| UC04 | **Rédiger le rapport Sprint 1 (DOC)** | Serigne Gningue | 3 h | J7 | Documenter les résultats du sprint (avancement, obstacles, solutions). |
| UC05 | **Préparer le backlog du Sprint 2 (DOC)** | Serigne Gningue | 3 h | J8 | Planification et définition des stories pour le Sprint 2 (consultation et amélioration backend). |
| UC06 | **Créer l’interface graphique (Frontend)** | Siileye Lamine | 10 h | J2–J7 | Développer l’interface de base en React : page d’accueil, page “Créer un dossier”. |
| UC07 | **Rédiger le Product Backlog (DOC)** | Siileye Lamine | 3 h | J1–J2 | Documenter la vision globale du produit et des fonctionnalités à venir. |
| UC08 | **Préparer la présentation PowerPoint** | Siileye Lamine | 2 h | J7–J8 | Créer la présentation du Sprint 1 pour la rencontre d’équipe / remise. |

---

## Répartition des efforts estimés

| Membre | Heures totales | Rôle |
|:--------|:----------------|:-----|
| **Sou Akinan** | 20 h | Backend – Création dossier + Sprint Backlog |
| **Serigne Gningue** | 18 h | Backend – Consultation dossier + Docs Sprint 1–2 |
| **Siileye Lamine** | 15 h | Frontend – Interface + Product Backlog + Présentation |

---

## Définition de « Done »
- Le backend permet la **création** et la **consultation** d’un dossier complet.  
- Le frontend affiche une **interface fonctionnelle de base** pour interagir avec le backend.  
- Tous les documents (Product Backlog, Sprint Backlog, Rapport de Sprint) sont complétés.  
- Les commits sont propres et associés à leurs auteurs respectifs
---

## Risques et Limites

| Risque | Impact | Mesure d’atténuation |
|--------|---------|-----------------------|
| Difficulté de communication entre backend et frontend | Moyen | Préparer une route REST simple et documentée avant l’intégration. |
| Charge de travail inégale | Moyen | Ajuster les heures selon l’avancement de chacun dans les prochains sprints. |
| Mauvaise synchronisation des versions (Git) | Faible | Utiliser des branches individuelles et merge requests claires. |

---

## Préparation du Sprint 2
Objectif du prochain sprint :
- Améliorer la **consultation** et la **modification** de dossiers.  
- Ajouter la **création de consultations médicales** (diagnostic, prescription).  
- Relier complètement le **frontend React** au backend Django.  
- Débuter les tests automatisés.
