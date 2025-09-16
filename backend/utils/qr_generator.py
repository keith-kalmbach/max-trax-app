import qrcode
from io import BytesIO
import base64
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
import json

def generate_tool_qr(tool_id, tool_name=None, location_code=None):
    """Generate QR code for a tool"""
    qr_data = {
        'type': 'tool',
        'tool_id': tool_id,
        'name': tool_name,
        'location': location_code
    }
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for web display
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return {
        'qr_code': f"data:image/png;base64,{img_str}",
        'qr_data': qr_data,
        'image': img
    }

def generate_kit_qr(kit_number, kit_name=None, work_order_number=None):
    """Generate QR code for a kit"""
    qr_data = {
        'type': 'kit',
        'kit_number': kit_number,
        'name': kit_name,
        'work_order': work_order_number
    }
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return {
        'qr_code': f"data:image/png;base64,{img_str}",
        'qr_data': qr_data,
        'image': img
    }

def generate_qr_labels_pdf(tools_data, filename="tool_labels.pdf"):
    """Generate a PDF with QR code labels for multiple tools"""
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Label dimensions (2x4 labels per page)
    label_width = 4 * inch
    label_height = 2 * inch
    margin = 0.5 * inch
    
    labels_per_row = 2
    labels_per_col = 4
    
    x_positions = [margin, margin + label_width]
    y_positions = [height - margin - (i + 1) * label_height for i in range(labels_per_col)]
    
    current_label = 0
    
    for tool in tools_data:
        if current_label >= labels_per_row * labels_per_col:
            c.showPage()  # New page
            current_label = 0
        
        row = current_label // labels_per_row
        col = current_label % labels_per_row
        
        x = x_positions[col]
        y = y_positions[row]
        
        # Generate QR code for this tool
        qr_result = generate_tool_qr(
            tool['tool_id'], 
            tool.get('name'), 
            tool.get('location_code')
        )
        
        # Save QR image temporarily
        qr_img_buffer = BytesIO()
        qr_result['image'].save(qr_img_buffer, format='PNG')
        qr_img_buffer.seek(0)
        
        # Draw QR code
        qr_size = 1.2 * inch
        c.drawInlineImage(qr_img_buffer, x + 0.1 * inch, y + 0.6 * inch, qr_size, qr_size)
        
        # Draw tool information
        c.setFont("Helvetica-Bold", 12)
        c.drawString(x + 0.1 * inch, y + 0.4 * inch, f"Tool: {tool['tool_id']}")
        
        c.setFont("Helvetica", 10)
        c.drawString(x + 0.1 * inch, y + 0.25 * inch, tool.get('name', 'Unknown Tool')[:30])
        c.drawString(x + 0.1 * inch, y + 0.1 * inch, f"Location: {tool.get('location_code', 'N/A')}")
        
        current_label += 1
    
    c.save()
    buffer.seek(0)
    return buffer

def parse_qr_data(qr_string):
    """Parse QR code data back to dictionary"""
    try:
        return json.loads(qr_string)
    except json.JSONDecodeError:
        # Fallback for simple string format
        return {'raw_data': qr_string}
