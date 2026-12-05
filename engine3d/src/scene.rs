use bevy::prelude::*;
use std::collections::HashSet;

#[derive(Resource, Debug)]
pub struct SceneManager {
    active_scene: String,
    scenes: HashSet<String>,
}

impl Default for SceneManager {
    fn default() -> Self {
        let mut scenes = HashSet::new();
        scenes.insert("Main".to_string());

        Self {
            active_scene: "Main".to_string(),
            scenes,
        }
    }
}

impl SceneManager {
    pub fn create_scene(&mut self, name: impl Into<String>) {
        self.scenes.insert(name.into());
    }

    pub fn set_active_scene(&mut self, name: &str) -> bool {
        if self.scenes.contains(name) {
            self.active_scene = name.to_string();
            true
        } else {
            false
        }
    }

    pub fn active_scene(&self) -> &str {
        &self.active_scene
    }

    pub fn contains(&self, name: &str) -> bool {
        self.scenes.contains(name)
    }

    pub fn scene_names(&self) -> Vec<String> {
        let mut names: Vec<String> = self.scenes.iter().cloned().collect();
        names.sort();
        names
    }
}