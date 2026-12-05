
use bevy::prelude::*;
use bevy_egui::{egui, EguiContexts};
use crate::scientific::{
    generate_equation_mesh,
    ScientificSurface,
};
#[derive(Resource)]
pub struct EquationEditor {
    pub expression: String,
    pub submitted: String,
    pub status: String,
}

impl Default for EquationEditor {
    
fn default() -> Self {
    let submitted = std::env::var("NEXUS_GRAPH_EQUATION")
        .unwrap_or_default();

    let expression = if submitted.is_empty() {
        "1.5 * sin(x) * cos(y)".to_string()
    } else {
        submitted.clone()
    };

    let status = if submitted.is_empty() {
        "Enter an equation and press Plot.".to_string()
    } else {
        "Equation received from NEXUS Python runtime.".to_string()
    };

    Self {
        expression,
        submitted,
        status,
    }
}

}


pub fn equation_bar(
    mut contexts: EguiContexts,
    mut editor: ResMut<EquationEditor>,
) -> Result {
    let mut submit = false;

    egui::Window::new("NEXUS SCIENCE")
        .anchor(
            egui::Align2::CENTER_TOP,
            egui::vec2(0.0, 5.0),
        )
        .collapsible(false)
        .resizable(false)
        .show(contexts.ctx_mut()?, |ui| {
            ui.horizontal(|ui| {
                ui.label("z =");

                let response = ui.add(
                    egui::TextEdit::singleline(&mut editor.expression)
                        .desired_width(420.0)
                        .hint_text("Enter a mathematical equation...")
                );

                let enter_pressed =
                    response.lost_focus()
                    && ui.input(|input| {
                        input.key_pressed(egui::Key::Enter)
                    });

                if ui.button("Plot").clicked() || enter_pressed {
                    submit = true;
                }
            });

            ui.label(&editor.status);
        });

    if submit {
        editor.submitted = editor.expression.clone();
        editor.status = "Generating surface...".to_string();
    }

    Ok(())
}

pub fn apply_equation(
    mut commands: Commands,
    mut editor: ResMut<EquationEditor>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    old_surfaces: Query<Entity, With<ScientificSurface>>,
    mut last_processed: Local<String>,
) {
    let equation = editor.submitted.clone();

    if equation.is_empty() || equation == *last_processed {
        return;
    }

    *last_processed = equation.clone();

    match generate_equation_mesh(&equation, 120, 6.0) {
        Ok(mesh) => {
            let mesh_handle = meshes.add(mesh);

            let material = materials.add(StandardMaterial {
                base_color: Color::WHITE,
                perceptual_roughness: 0.65,
                ..default()
            });

            // Replace the previous scientific surface.
            for entity in &old_surfaces {
                commands.entity(entity).despawn();
            }

            commands.spawn((
                Mesh3d(mesh_handle),
                MeshMaterial3d(material),
                Transform::from_xyz(0.0, 0.5, 0.0),
                Name::new("NEXUS Scientific Surface"),
                ScientificSurface,
            ));

            editor.status = format!("Plotted: z = {}", equation);

            println!("[NEXUS SCIENCE] Equation plotted: {}", equation);
        }

        Err(error) => {
            editor.status = format!("Equation error: {}", error);
            println!("[NEXUS SCIENCE] {}", error);
        }
    }
}
