import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from datetime import datetime

class PDFGenerator:
    def __init__(self, db_manager):
        self.db = db_manager
        
        # Ensure exports dir exists
        self.export_dir = os.path.join(os.path.dirname(__file__), 'exports')
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)

    def generate_report(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.export_dir, f"network_report_{timestamp}.pdf")
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1 # Center
        )
        elements.append(Paragraph("Secure SNMP Monitor Report", title_style))
        elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Devices Summary
        elements.append(Paragraph("1. Devices Summary", styles['Heading2']))
        devices = self.db.get_all_devices()
        
        if devices:
            data = [["IP Address", "Hostname", "SNMP Version", "Status"]]
            for dev in devices:
                data.append([dev['ip'], str(dev['hostname']), dev['version_snmp'], dev['status']])
                
            t = Table(data, colWidths=[100, 150, 100, 100])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 12),
                ('BACKGROUND', (0,1), (-1,-1), colors.beige),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            elements.append(t)
        else:
            elements.append(Paragraph("No devices found.", styles['Normal']))
            
        elements.append(Spacer(1, 20))
        
        # Recent Alerts
        elements.append(Paragraph("2. Recent Alerts", styles['Heading2']))
        alerts = self.db.get_alerts(limit=20)
        
        if alerts:
            data = [["Timestamp", "IP Address", "Type", "Severity"]]
            for alt in alerts:
                data.append([alt['timestamp'], alt['ip'], alt['type'], alt['severity']])
                
            t = Table(data, colWidths=[120, 100, 120, 100])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.darkred),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 12),
                ('BACKGROUND', (0,1), (-1,-1), colors.mistyrose),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            elements.append(t)
        else:
            elements.append(Paragraph("No recent alerts.", styles['Normal']))
            
        # Build PDF
        doc.build(elements)
        return filename
