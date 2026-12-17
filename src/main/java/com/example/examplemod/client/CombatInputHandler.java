package com.example.examplemod.client;

import com.example.examplemod.ModAttachmentsAndNetwork;
import com.example.examplemod.TransformersG1Mod;

import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.network.PacketDistributor;

@EventBusSubscriber(modid = TransformersG1Mod.MODID, value = Dist.CLIENT)
public final class CombatInputHandler {
    private CombatInputHandler() {
    }

    private static boolean combatActive() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player != null
                && mc.screen == null
                && EnergonHudAndCamera.ClientState.stance() != 0;
    }

    @SubscribeEvent
    public static void onMouseButton(InputEvent.MouseButton.Pre event) {
        if (!combatActive()) {
            return;
        }
        if (event.getAction() == org.lwjgl.glfw.GLFW.GLFW_PRESS
                && (event.getButton() == 0 || event.getButton() == 1)) {
            PacketDistributor.sendToServer(new ModAttachmentsAndNetwork.CombatActionPayload(event.getButton()));
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onInteractionKey(InputEvent.InteractionKeyMappingTriggered event) {
        if (!combatActive()) {
            return;
        }
        if (event.isAttack() || event.isUseItem()) {
            PacketDistributor.sendToServer(
                    new ModAttachmentsAndNetwork.CombatActionPayload(event.isAttack() ? 0 : 1));
            event.setSwingHand(false);
            event.setCanceled(true);
        }
    }
}
