use bevy::prelude::*;

pub fn spawn_camera(commands: &mut Commands) {
    commands.spawn((
        Camera3d::default(),
        Transform::from_xyz(10.0, 8.0, 14.0)
            .looking_at(Vec3::ZERO, Vec3::Y),
    ));
}