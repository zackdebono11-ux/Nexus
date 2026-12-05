use bevy::prelude::*;

#[derive(Component, Debug, Clone)]
pub struct NexusEntity {
    pub name: String,
}

impl NexusEntity {
    pub fn new(name: impl Into<String>) -> Self {
        Self {
            name: name.into(),
        }
    }
}

#[derive(Component, Debug, Clone)]
pub struct SceneMembership {
    pub scene_name: String,
}

impl SceneMembership {
    pub fn new(scene_name: impl Into<String>) -> Self {
        Self {
            scene_name: scene_name.into(),
        }
    }
}