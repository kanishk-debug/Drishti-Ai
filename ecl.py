import json
from datetime import datetime

# TPE331 standard induction inspection checklist
def get_blank_ecl():
    return {
        "aircraft": "HAL HTT-40",
        "engine": "Honeywell TPE331-12B",
        "inspection_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "inspector": "Engineer",
        "items": [
            {
                "id": 1,
                "section": "Reduction Gearbox",
                "check": "Visual condition of gearbox casing",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 2,
                "section": "Compressor Section",
                "check": "Inspect compressor inlet for FOD and damage",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 3,
                "section": "Combustion Section",
                "check": "External casing condition, no cracks or hot spots",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 4,
                "section": "Turbine Section",
                "check": "Exhaust condition, no cracks or excessive discolouration",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 5,
                "section": "Fuel System",
                "check": "Fuel lines, no leaks, chafing or damage",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 6,
                "section": "Oil System",
                "check": "Oil lines and fittings, no leaks or staining",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 7,
                "section": "Accessory Section",
                "check": "All accessories secure, no loose components",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 8,
                "section": "General",
                "check": "FOD check - no tools, rags or debris",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 9,
                "section": "General",
                "check": "All protective caps and covers removed",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            },
            {
                "id": 10,
                "section": "General",
                "check": "Safety wire intact on all primary fasteners",
                "status": "PENDING",
                "findings": "",
                "severity": 0,
                "photo_attached": False
            }
        ]
    }

def update_ecl_from_vision(ecl, vision_output):
    # Map vision findings to relevant ECL items
    defects = vision_output.get('defects_found', [])
    condition = vision_output.get('condition', 'Good')
    severity = vision_output.get('severity', 1)
    ecl_status = vision_output.get('ecl_status', 'PASS')
    component = vision_output.get('component_identified', 'Unknown')
    action = vision_output.get('recommended_action', '')

    # Keywords that map to specific ECL items
    mappings = {
        'FOD': 8,
        'rag': 8,
        'debris': 8,
        'tool': 8,
        'cap': 9,
        'cover': 9,
        'safety wire': 10,
        'zip-tie': 10,
        'fastener': 10,
        'fuel': 5,
        'oil': 6,
        'hose': 5,
        'exhaust': 4,
        'rust': 4,
        'accessory': 7,
    }

    updated_items = set()

    for defect in defects:
        defect_lower = defect.lower()
        for keyword, item_id in mappings.items():
            if keyword.lower() in defect_lower:
                for item in ecl['items']:
                    if item['id'] == item_id:
                        item['status'] = ecl_status
                        item['findings'] = defect
                        item['severity'] = severity
                        item['photo_attached'] = True
                        updated_items.add(item_id)

    # Items not updated get PASS if condition is good
    for item in ecl['items']:
        if item['id'] not in updated_items and item['status'] == 'PENDING':
            item['status'] = 'PASS' if condition in ['Good', 'Fair'] else 'FLAG'

    return ecl

def print_ecl(ecl):
    print(f"\n{'='*50}")
    print(f"EQUIPMENT CHECK LIST")
    print(f"Aircraft: {ecl['aircraft']}")
    print(f"Engine: {ecl['engine']}")
    print(f"Date: {ecl['inspection_date']}")
    print(f"{'='*50}")
    for item in ecl['items']:
        status_symbol = {
            'PASS': '✓',
            'FAIL': '✗',
            'FLAG': '⚠',
            'PENDING': '○'
        }.get(item['status'], '○')
        print(f"{status_symbol} [{item['section']}] {item['check']}")
        if item['findings']:
            print(f"  → Finding: {item['findings']}")
    print(f"{'='*50}\n")

if __name__ == '__main__':
    ecl = get_blank_ecl()
    
    # Test with the vision output we got
    sample_vision = {
        "component_identified": "Piston engine compartment",
        "condition": "Poor",
        "defects_found": [
            "Critical FOD/Fire Hazard: Cloth rag left on engine",
            "Surface rust on exhaust system",
            "Safety wire not visible on primary fasteners",
            "Oil and grime accumulation"
        ],
        "severity": 9,
        "ecl_status": "FAIL",
        "recommended_action": "Ground aircraft immediately. Remove rag."
    }
    
    ecl = update_ecl_from_vision(ecl, sample_vision)
    print_ecl(ecl)