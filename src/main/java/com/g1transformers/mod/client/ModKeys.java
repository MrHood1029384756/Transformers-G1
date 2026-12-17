package com.g1transformers.mod.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import org.lwjgl.glfw.GLFW;

@EventBusSubscriber(modid = com.g1transformers.mod.G1TransformersMod.MODID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class ModKeys {
    public static final KeyMapping TRANSFORM = new KeyMapping(
            "key.g1transformers.transform", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_R, "key.categories.g1transformers");
    public static final KeyMapping MELEE = new KeyMapping(
            "key.g1transformers.melee", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_G, "key.categories.g1transformers");
    public static final KeyMapping RANGED = new KeyMapping(
            "key.g1transformers.ranged", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_Z, "key.categories.g1transformers");
    public static final KeyMapping SPECIAL = new KeyMapping(
            "key.g1transformers.special", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_V, "key.categories.g1transformers");

    @SubscribeEvent
    public static void onRegisterKeyMappings(RegisterKeyMappingsEvent event) {
        event.register(TRANSFORM);
        event.register(MELEE);
        event.register(RANGED);
        event.register(SPECIAL);
    }

    private ModKeys() {
    }
}
