package com.example.examplemod.client;

import com.example.examplemod.TransformersG1Mod;
import net.minecraft.client.KeyMapping;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import org.lwjgl.glfw.GLFW;

@EventBusSubscriber(modid = TransformersG1Mod.MODID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class ModKeyBindings {
    public static final String CATEGORY = "key.categories.transformers_g1";

    public static final KeyMapping KEY_TRANSFORM = new KeyMapping(
            "key.transformers_g1.transform", GLFW.GLFW_KEY_R, CATEGORY);
    public static final KeyMapping KEY_MELEE_STANCE = new KeyMapping(
            "key.transformers_g1.melee", GLFW.GLFW_KEY_G, CATEGORY);
    public static final KeyMapping KEY_RANGED_STANCE = new KeyMapping(
            "key.transformers_g1.ranged", GLFW.GLFW_KEY_Z, CATEGORY);
    public static final KeyMapping KEY_WEAPON_TOGGLE = new KeyMapping(
            "key.transformers_g1.axe", GLFW.GLFW_KEY_V, CATEGORY);
    public static final KeyMapping KEY_MUSIC = new KeyMapping(
            "key.transformers_g1.music", GLFW.GLFW_KEY_M, CATEGORY);

    private ModKeyBindings() {
    }

    @SubscribeEvent
    public static void onRegisterKeys(RegisterKeyMappingsEvent event) {
        event.register(KEY_TRANSFORM);
        event.register(KEY_MELEE_STANCE);
        event.register(KEY_RANGED_STANCE);
        event.register(KEY_WEAPON_TOGGLE);
        event.register(KEY_MUSIC);
    }
}
