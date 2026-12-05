mod engine;
mod entity;
mod scene;
mod camera;
mod equation;
mod scientific;
mod lighting;
mod materials;
mod mesh;
mod rendering;
mod camera_controller;
use engine::Nexus3dEngine;

fn main() {
    println!("================================");
    println!("       NEXUS 3D ENGINE");
    println!("================================");

    let mut engine = Nexus3dEngine::new("NEXUS 3D Engine");

    // Create scenes
    engine.create_scene("World");
    engine.create_scene("ScientificLab");

    // Select the active scene
    engine.set_active_scene("World");

    // Create entities
    match engine.spawn_entity("Player", "World") {
        Ok(entity) => println!("Created Player: {:?}", entity),
        Err(error) => println!("Error: {}", error),
    }

    match engine.spawn_entity("Environment", "World") {
        Ok(entity) => println!("Created Environment: {:?}", entity),
        Err(error) => println!("Error: {}", error),
    }

    println!("Active scene: {}", engine.active_scene());

    // Start the engine
    engine.run();
}