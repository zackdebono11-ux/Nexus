use bevy::prelude::*;
use crate::rendering::NexusRenderingPlugin;
use crate::entity::{NexusEntity, SceneMembership};
use crate::scene::SceneManager;

pub struct NexusCorePlugin;

impl Plugin for NexusCorePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<SceneManager>();
    }
}

pub struct Nexus3dEngine {
    app: App,
}

impl Nexus3dEngine {
    pub fn new(title: &str) -> Self {
        let mut app = App::new();

        app.add_plugins(
            DefaultPlugins.set(WindowPlugin {
                primary_window: Some(Window {
                    title: title.to_string(),
                    ..default()
                }),
                ..default()
            }),
        );

        app.add_plugins(NexusCorePlugin);
        app.add_plugins(NexusRenderingPlugin);

        Self { app }
    }

    pub fn create_scene(&mut self, name: &str) {
        self.app
            .world_mut()
            .resource_mut::<SceneManager>()
            .create_scene(name);
    }

    pub fn set_active_scene(&mut self, name: &str) -> bool {
        self.app
            .world_mut()
            .resource_mut::<SceneManager>()
            .set_active_scene(name)
    }

    pub fn active_scene(&self) -> String {
        self.app
            .world()
            .resource::<SceneManager>()
            .active_scene()
            .to_string()
    }

    pub fn spawn_entity(
        &mut self,
        name: &str,
        scene_name: &str,
    ) -> Result<Entity, String> {
        let scene_exists = self
            .app
            .world()
            .resource::<SceneManager>()
            .contains(scene_name);

        if !scene_exists {
            return Err(format!("Scene '{}' does not exist.", scene_name));
        }

        let entity = self.app.world_mut().spawn((
            NexusEntity::new(name),
            SceneMembership::new(scene_name),
            Transform::default(),
            GlobalTransform::default(),
        ));

        Ok(entity.id())
    }

    pub fn run(mut self) {
        self.app.run();
    }
}