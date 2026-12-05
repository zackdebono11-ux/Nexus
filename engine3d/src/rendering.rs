use crate::camera_controller::NexusCameraControllerPlugin;
use bevy::prelude::*;
use bevy_egui::{
    EguiPlugin,
    EguiPrimaryContextPass,
};

use crate::camera::spawn_camera;
use crate::lighting::spawn_lighting;
use crate::mesh::spawn_world;
use crate::scientific::spawn_scientific_surface;
use crate::equation::{
    EquationEditor,
    equation_bar,
    apply_equation,
};

pub struct NexusRenderingPlugin;

impl Plugin for NexusRenderingPlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins(EguiPlugin::default());
        app.add_plugins(NexusCameraControllerPlugin);

        app.init_resource::<EquationEditor>();

        app.add_systems(Startup, setup_rendering);

        app.add_systems(
            EguiPrimaryContextPass,
            equation_bar,
        );

        app.add_systems(
            Update,
            apply_equation,
        );
    }
}

fn setup_rendering(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    spawn_camera(&mut commands);
    spawn_lighting(&mut commands);

    spawn_world(
        &mut commands,
        &mut meshes,
        &mut materials,
    );

    spawn_scientific_surface(
        &mut commands,
        &mut meshes,
        &mut materials,
    );

    commands.insert_resource(ClearColor(
        Color::srgb(0.025, 0.035, 0.06),
    ));

    println!("[NEXUS] Rendering system initialized.");
    println!("[NEXUS] Camera initialized.");
    println!("[NEXUS] Lighting initialized.");
    println!("[NEXUS] World geometry generated.");
    println!("[NEXUS] Equation editor initialized.");
}
