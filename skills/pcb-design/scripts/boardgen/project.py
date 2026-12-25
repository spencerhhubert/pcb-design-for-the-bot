"""Write a board's .kicad_pro: the design rules its fabricator's process allows, with margin, and its net classes."""
import json

# JLCPCB's standard process, read 2026-10-04 (track and space 0.10 mm on 1 to 2 layers and 0.09 mm on more, via
# 0.15 mm hole in a 0.25 mm pad at the least, 0.3 mm from copper to a routed edge), with margin.
RULES = {
    'allow_blind_buried_vias': False, 'allow_microvias': False,
    'max_error': 0.005, 'min_clearance': 0.15, 'min_connection': 0.0, 'min_copper_edge_clearance': 0.3,
    'min_groove_width': 0.0, 'min_hole_clearance': 0.25, 'min_hole_to_hole': 0.25, 'min_microvia_diameter': 0.2,
    'min_microvia_drill': 0.1, 'min_resolved_spokes': 2, 'min_silk_clearance': 0.15, 'min_text_height': 1.0,
    'min_text_thickness': 0.15, 'min_through_hole_diameter': 0.3, 'min_track_width': 0.15,
    'min_via_annular_width': 0.125, 'min_via_diameter': 0.45, 'solder_mask_to_copper_clearance': 0.005,
    'use_height_for_length_calcs': True,
}

# Strict DRC severities: elevate every electrical, fab-yield, thermal, courtyard, and silk-over-pad risk to error
# so nothing real can hide behind a warning.
STRICT_SEVERITIES = {
    'annular_width': 'error',
    'clearance': 'error',
    'connection_width': 'error',
    'copper_edge_clearance': 'error',
    'copper_sliver': 'error',
    'courtyards_overlap': 'error',
    'creepage': 'error',
    'drill_out_of_range': 'error',
    'duplicate_footprints': 'error',
    'extra_footprint': 'error',
    'footprint': 'error',
    'hole_clearance': 'error',
    'hole_near_hole': 'error',
    'hole_to_hole': 'error',
    'holes_co_located': 'error',
    'invalid_outline': 'error',
    'item_on_disabled_layer': 'error',
    'items_not_allowed': 'error',
    'malformed_courtyard': 'error',
    'mirrored_text_on_front_layer': 'error',
    'missing_footprint': 'error',
    'net_conflict': 'error',
    'nonmirrored_text_on_back_layer': 'error',
    'padstack': 'error',
    'shorting_items': 'error',
    'silk_over_copper': 'error',
    'solder_mask_bridge': 'error',
    'starved_thermal': 'error',
    'text_height': 'error',
    'text_thickness': 'error',
    'through_hole_pad_without_hole': 'error',
    'track_angle': 'error',
    'track_width': 'error',
    'tracks_crossing': 'error',
    'unconnected_items': 'error',
    'unresolved_variable': 'error',
    'zone_has_empty_net': 'error',
    'zones_intersect': 'error',
}


def netClass(item):
    base = {'bus_width': 12, 'diff_pair_gap': 0.25, 'diff_pair_via_gap': 0.25, 'diff_pair_width': 0.2,
            'line_style': 0, 'microvia_diameter': 0.3, 'microvia_drill': 0.1, 'pcb_color': 'rgba(0, 0, 0, 0.000)',
            'schematic_color': 'rgba(0, 0, 0, 0.000)', 'wire_width': 6, 'tuning_profile': '',
            'priority': 2147483647 if item['name'] == 'Default' else 0}
    base.update(item)
    return base


def writeProject(circuit, classes, patterns, rules=None, severities=None):
    """CLASSES: dicts of name, clearance, track_width, via_diameter, via_drill (the first must be 'Default').
    PATTERNS: (net name or wildcard pattern, class name). SEVERITIES: DRC rule -> 'error', 'warning' or 'ignore',
    for rules whose findings a board has justified."""
    all_rules = dict(RULES)
    all_rules.update(rules or {})
    settings = {
        'defaults': {'board_outline_line_width': 0.1, 'copper_line_width': 0.2, 'copper_text_size_h': 1.5,
                     'copper_text_size_v': 1.5, 'copper_text_thickness': 0.3, 'silk_line_width': 0.15,
                     'silk_text_size_h': 1.0, 'silk_text_size_v': 1.0, 'silk_text_thickness': 0.15},
        'rules': all_rules,
        'track_widths': [0.0] + sorted({c['track_width'] for c in classes}),
        'via_dimensions': [{'diameter': 0.0, 'drill': 0.0}] + [
            {'diameter': d, 'drill': h} for d, h in sorted({(c['via_diameter'], c['via_drill']) for c in classes})],
    }
    all_severities = dict(STRICT_SEVERITIES)
    all_severities.update(severities or {})
    settings['rule_severities'] = all_severities
    project = {
        'board': {'design_settings': settings},
        'meta': {'filename': circuit.name + '.kicad_pro', 'version': 3},
        'net_settings': {'classes': [netClass(c) for c in classes], 'meta': {'version': 4},
                         'netclass_patterns': [{'netclass': cls, 'pattern': pattern} for pattern, cls in patterns]},
        'pcbnew': {'page_layout_descr_file': ''},
        'schematic': {'legacy_lib_dir': '', 'legacy_lib_list': []},
        'sheets': [],
        'text_variables': {},
    }
    (circuit.library.folder / (circuit.name + '.kicad_pro')).write_text(json.dumps(project, indent=2) + '\n')
