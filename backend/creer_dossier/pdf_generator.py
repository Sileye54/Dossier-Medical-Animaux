"""
Generateur de PDF pour les dossiers medicaux veterinaires DOSMEDAN
Compatible avec le backend creer_dossier existant
"""
from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, Image
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class DossierPDFGenerator:
    """
    Generateur de PDF pour un dossier medical complet.
    """
    
    def __init__(self, patient):
        """
        Initialise le generateur avec un patient.
        
        Args:
            patient: Instance du modele Patient
        """
        self.patient = patient
        self.proprietaire = patient.proprietaire
        self.consultations = patient.consultations.select_related(
            'cree_par', 'modifie_par'
        ).prefetch_related('prescriptions').all()
        
        # Configuration du buffer
        self.buffer = BytesIO()
        
        # Configuration de la page
        self.page_width, self.page_height = A4
        
        # Styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configure les styles personnalises."""
        # Style pour le titre principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Style pour les sous-titres
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495E'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Style pour le texte normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=6,
            leading=14
        ))
        
        # Style pour les metadonnees
        self.styles.add(ParagraphStyle(
            name='Metadata',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#7F8C8D'),
            spaceAfter=4,
            leading=11
        ))
    
    def _add_header(self, elements):
        """Ajoute l'en-tete du document."""
        # Titre principal
        title = Paragraph(
            "DOSSIER MEDICAL VETERINAIRE",
            self.styles['CustomTitle']
        )
        elements.append(title)
        
        # Informations de generation
        date_generation = datetime.now().strftime("%d/%m/%Y a %H:%M")
        info_text = "<i>Genere le {}</i>".format(date_generation)
        info = Paragraph(info_text, self.styles['Metadata'])
        elements.append(info)
        elements.append(Spacer(1, 20))
        
        # Ligne de separation
        line_data = [[''] * 2]
        line_table = Table(line_data, colWidths=[self.page_width - 100])
        line_table.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 2, colors.HexColor('#3498DB')),
        ]))
        elements.append(line_table)
        elements.append(Spacer(1, 20))
    
    def _add_patient_info(self, elements):
        """Ajoute les informations du patient."""
        # Titre de section
        section_title = Paragraph(
            "INFORMATIONS DU PATIENT",
            self.styles['CustomHeading']
        )
        elements.append(section_title)
        
        # Donnees du patient
        data = [
            ['Dossier No:', self.patient.dossier_id or 'N/A'],
            ['Nom:', self.patient.nom],
            ['Espece:', self.patient.espece],
            ['Date de naissance:', self.patient.date_naissance.strftime("%d/%m/%Y") if self.patient.date_naissance else 'Non renseignee'],
            ['Sexe:', self.patient.sexe or 'Non renseigne'],
        ]
        
        # Tracabilite
        if hasattr(self.patient, 'cree_par') and self.patient.cree_par:
            cree_par_info = "{} le {}".format(
                self.patient.cree_par.username,
                self.patient.date_creation.strftime('%d/%m/%Y a %H:%M')
            )
            data.append(['Cree par:', cree_par_info])
        
        if hasattr(self.patient, 'modifie_par') and self.patient.modifie_par:
            modifie_par_info = "{} le {}".format(
                self.patient.modifie_par.username,
                self.patient.date_modification.strftime('%d/%m/%Y a %H:%M')
            )
            data.append(['Derniere modification:', modifie_par_info])
        
        # Tableau patient
        patient_table = Table(data, colWidths=[150, 350])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2C3E50')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(patient_table)
        elements.append(Spacer(1, 20))
    
    def _add_proprietaire_info(self, elements):
        """Ajoute les informations du proprietaire."""
        section_title = Paragraph(
            "PROPRIETAIRE",
            self.styles['CustomHeading']
        )
        elements.append(section_title)
        
        data = [
            ['Nom:', self.proprietaire.nom],
            ['Telephone:', self.proprietaire.telephone or 'Non renseigne'],
            ['Courriel:', self.proprietaire.courriel or 'Non renseigne'],
        ]
        
        prop_table = Table(data, colWidths=[150, 350])
        prop_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2C3E50')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(prop_table)
        elements.append(Spacer(1, 30))
    
    def _add_consultations(self, elements):
        """Ajoute toutes les consultations."""
        section_title = Paragraph(
            "CONSULTATIONS ({})".format(self.consultations.count()),
            self.styles['CustomHeading']
        )
        elements.append(section_title)
        
        if not self.consultations.exists():
            no_consult = Paragraph(
                "<i>Aucune consultation enregistree</i>",
                self.styles['Metadata']
            )
            elements.append(no_consult)
            elements.append(Spacer(1, 20))
            return
        
        for idx, consultation in enumerate(self.consultations, 1):
            # Titre de consultation
            consult_title = Paragraph(
                "<b>Consultation #{}</b> - {}".format(
                    idx,
                    consultation.date.strftime('%d/%m/%Y')
                ),
                self.styles['CustomBody']
            )
            elements.append(consult_title)
            elements.append(Spacer(1, 8))
            
            # Donnees consultation
            consult_data = [
                ['Date:', consultation.date.strftime('%d/%m/%Y')],
                ['Motif:', consultation.motif or 'Non renseigne'],
                ['Diagnostic:', consultation.diagnostic or 'Non renseigne'],
            ]
            
            # Tracabilite
            if hasattr(consultation, 'cree_par') and consultation.cree_par:
                cree_text = "{} - {}".format(
                    consultation.cree_par.username,
                    consultation.date_creation.strftime('%d/%m/%Y %H:%M')
                )
                consult_data.append(['Veterinaire:', cree_text])
            
            consult_table = Table(consult_data, colWidths=[100, 400])
            consult_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F6F3')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2C3E50')),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#A9DFBF')),
            ]))
            elements.append(consult_table)
            
            # Prescriptions associees
            prescriptions = consultation.prescriptions.all()
            if prescriptions.exists():
                elements.append(Spacer(1, 8))
                presc_title = Paragraph(
                    "<b>Prescriptions ({}):</b>".format(prescriptions.count()),
                    self.styles['CustomBody']
                )
                elements.append(presc_title)
                
                for presc in prescriptions:
                    presc_data = [
                        ['Medicament:', presc.medicament],
                        ['Posologie:', presc.posologie],
                        ['Duree:', presc.duree or 'Non precisee'],
                    ]
                    
                    if presc.notes:
                        presc_data.append(['Notes:', presc.notes])
                    
                    presc_table = Table(presc_data, colWidths=[100, 400])
                    presc_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#FEF9E7')),
                        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2C3E50')),
                        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                        ('TOPPADDING', (0, 0), (-1, -1), 4),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#F9E79F')),
                    ]))
                    elements.append(presc_table)
                    elements.append(Spacer(1, 6))
            
            elements.append(Spacer(1, 15))
            
            # Ligne de separation entre consultations
            if idx < self.consultations.count():
                separator = Table([[''] * 2], colWidths=[500])
                separator.setStyle(TableStyle([
                    ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor('#BDC3C7')),
                ]))
                elements.append(separator)
                elements.append(Spacer(1, 15))
    
    def _add_footer(self, elements):
        """Ajoute le pied de page."""
        elements.append(Spacer(1, 30))
        
        date_generation = datetime.now().strftime('%d/%m/%Y a %H:%M:%S')
        footer_text = """
        <para align=center>
        <font size=8 color="#7F8C8D">
        Document genere par DOSMEDAN - Systeme de gestion veterinaire<br/>
        Date de generation: {}<br/>
        Ce document est confidentiel et destine uniquement a un usage medical
        </font>
        </para>
        """.format(date_generation)
        footer = Paragraph(footer_text, self.styles['Normal'])
        elements.append(footer)
    
    def generate(self):
        """
        Genere le PDF et retourne le buffer.
        
        Returns:
            BytesIO: Buffer contenant le PDF
        """
        # Creer le document
        doc = SimpleDocTemplate(
            self.buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=50,
            bottomMargin=50,
        )
        
        # Liste des elements du document
        elements = []
        
        # Construire le document
        self._add_header(elements)
        self._add_patient_info(elements)
        self._add_proprietaire_info(elements)
        self._add_consultations(elements)
        self._add_footer(elements)
        
        # Generer le PDF
        doc.build(elements)
        
        # Remettre le pointeur au debut
        self.buffer.seek(0)
        
        return self.buffer
    
    def get_filename(self):
        """
        Retourne un nom de fichier approprie pour le PDF.
        
        Returns:
            str: Nom de fichier
        """
        date_str = datetime.now().strftime('%Y%m%d')
        if self.patient.dossier_id:
            dossier_id = self.patient.dossier_id
        else:
            dossier_id = "patient_{}".format(self.patient.id)
        return "dossier_{}_{}.pdf".format(dossier_id, date_str)
