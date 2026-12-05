
use bevy::prelude::*;
use bevy::input::mouse::{
    AccumulatedMouseMotion,
    AccumulatedMouseScroll,
    MouseButton,
};

pub struct NexusCameraControllerPlugin;

#[derive(Default)]
struct OrbitState {
    initialized: bool,
    yaw: f32,
    pitch: f32,
    distance: f32,
}

impl Plugin for NexusCameraControllerPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Update, orbit_camera);
    }
}

fn orbit_camera(
    motion: Res<AccumulatedMouseMotion>,
    scroll: Res<AccumulatedMouseScroll>,
    mouse: Res<ButtonInput<MouseButton>>,
    mut cameras: Query<&mut Transform, With<Camera3d>>,
    mut state: Local<OrbitState>,
) {
    let Ok(mut camera) = cameras.single_mut() else {
        return;
    };

    let target = Vec3::new(0.0, 0.5, 0.0);

    // Initialize orbit values from the existing camera.
    if !state.initialized {
        let offset = camera.translation - target;

        state.distance = offset.length().max(0.5);
        state.yaw = offset.x.atan2(offset.z);
        state.pitch = (offset.y / state.distance).asin();

        state.initialized = true;
    }

    // Rotate while holding the left mouse button.
    if mouse.pressed(MouseButton::Left) {
        let sensitivity = 0.005;

        state.yaw -= motion.delta.x * sensitivity;
        state.pitch += motion.delta.y * sensitivity;

        state.pitch = state.pitch.clamp(
            -1.45,
            1.45,
        );
    }

    // Zoom with the mouse wheel.
    state.distance *= (-scroll.delta.y * 0.12).exp();

    state.distance = state.distance.clamp(
        2.0,
        60.0,
    );

    // Calculate the camera's new position.
    let horizontal = state.distance * state.pitch.cos();

    camera.translation = target + Vec3::new(
        horizontal * state.yaw.sin(),
        state.distance * state.pitch.sin(),
        horizontal * state.yaw.cos(),
    );

    camera.look_at(target, Vec3::Y);
}
