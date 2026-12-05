use bevy::prelude::*;

pub fn create_materials(
    materials: &mut Assets<StandardMaterial>,
) -> (
    Handle<StandardMaterial>,
    Handle<StandardMaterial>,
    Handle<StandardMaterial>,
) {
    let ground = materials.add(StandardMaterial {
        base_color: Color::srgb(0.12, 0.16, 0.21),
        perceptual_roughness: 0.95,
        ..default()
    });

    let blue = materials.add(StandardMaterial {
        base_color: Color::srgb(0.05, 0.45, 0.95),
        metallic: 0.25,
        perceptual_roughness: 0.3,
        ..default()
    });

    let orange = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.35, 0.08),
        metallic: 0.15,
        perceptual_roughness: 0.4,
        ..default()
    });

    (ground, blue, orange)
}