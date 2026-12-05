
use bevy::prelude::*;
use bevy::asset::RenderAssetUsages;
use bevy::mesh::{Indices, PrimitiveTopology};
use std::str::FromStr;

#[derive(Component)]
pub struct ScientificSurface;

pub fn generate_height_field<F>(
    resolution: u32,
    half_extent: f32,
    height_function: F,
) -> Mesh
where
    F: Fn(f32, f32) -> f32,
{
    let resolution = resolution.clamp(2, 512);
    let side = resolution + 1;
    let step = (2.0 * half_extent) / resolution as f32;
    let epsilon = step * 0.5;

    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut colors = Vec::new();
    let mut indices = Vec::new();

    for z_index in 0..=resolution {
        for x_index in 0..=resolution {
            let x = -half_extent + x_index as f32 * step;
            let z = -half_extent + z_index as f32 * step;

            let height = height_function(x, z);
            positions.push([x, height, z]);

            let dx = (
                height_function(x + epsilon, z)
                - height_function(x - epsilon, z)
            ) / (2.0 * epsilon);

            let dz = (
                height_function(x, z + epsilon)
                - height_function(x, z - epsilon)
            ) / (2.0 * epsilon);

            let normal = Vec3::new(-dx, 1.0, -dz).normalize();
            normals.push([normal.x, normal.y, normal.z]);

            let t = ((height + 1.5) / 3.0).clamp(0.0, 1.0);

            colors.push([
                0.1 + 0.9 * t,
                0.2 + 0.5 * (1.0 - (2.0 * t - 1.0).abs()),
                1.0 - 0.8 * t,
                1.0,
            ]);
        }
    }

    for z in 0..resolution {
        for x in 0..resolution {
            let a = z * side + x;
            let b = a + 1;
            let c = a + side;
            let d = c + 1;

            indices.extend_from_slice(&[a, c, b, b, c, d]);
        }
    }

    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD
            | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_indices(Indices::U32(indices))
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, colors)
}

pub fn generate_equation_mesh(
    equation: &str,
    resolution: u32,
    half_extent: f32,
) -> Result<Mesh, String> {
    let expression = equation
        .trim()
        .strip_prefix("z =")
        .or_else(|| equation.trim().strip_prefix("z="))
        .unwrap_or(equation.trim())
        .trim();

    let parsed = meval::Expr::from_str(expression)
        .map_err(|e| format!("Invalid equation: {e}"))?;

    let function = parsed.bind2("x", "y")
        .map_err(|e| format!("Use x and y as the equation variables: {e}"))?;

    Ok(generate_height_field(
        resolution,
        half_extent,
        |x, y| {
            let value = function(x as f64, y as f64);

            if value.is_finite() {
                value.clamp(-1000.0, 1000.0) as f32
            } else {
                0.0
            }
        },
    ))
}

pub fn spawn_scientific_surface(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
) {
    let surface = generate_height_field(
        120,
        6.0,
        |x, z| 1.5 * x.sin() * z.cos(),
    );

    let mesh_handle = meshes.add(surface);

    let material = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        perceptual_roughness: 0.65,
        ..default()
    });

    commands.spawn((
        Mesh3d(mesh_handle),
        MeshMaterial3d(material),
        Transform::from_xyz(0.0, 0.5, 0.0),
        Name::new("NEXUS Scientific Surface"),
        ScientificSurface,
    ));

    println!("[NEXUS SCIENCE] Surface generated.");
    println!("[NEXUS SCIENCE] Resolution: 120 x 120");
}
