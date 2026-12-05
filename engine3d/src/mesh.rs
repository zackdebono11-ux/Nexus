
use bevy::prelude::*;

pub fn spawn_world(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
) {
    // Create a large ground plane.
    let ground_material = materials.add(StandardMaterial {
        base_color: Color::srgb(0.035, 0.045, 0.065),
        perceptual_roughness: 0.95,
        ..default()
    });

    commands.spawn((
        Mesh3d(meshes.add(
            Plane3d::default().mesh().size(30.0, 30.0)
        )),
        MeshMaterial3d(ground_material),
        Transform::default(),
    ));
}
