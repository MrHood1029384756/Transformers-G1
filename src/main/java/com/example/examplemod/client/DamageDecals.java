package com.example.examplemod.client;

import com.example.examplemod.ModAttachmentsAndNetwork;
import com.example.examplemod.TransformersG1Mod;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class DamageDecals {
    private static final Map<UUID, int[]> LEVELS = new ConcurrentHashMap<>();

    private DamageDecals() {
    }

    public static void handleSync(ModAttachmentsAndNetwork.SyncDamagePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> LEVELS.put(payload.player(), payload.levels()));
    }

    public static int[] levels(UUID playerId) {
        int[] lv = LEVELS.get(playerId);
        return lv != null ? lv : new int[12];
    }

    public static void clear(UUID playerId) {
        LEVELS.remove(playerId);
    }

    public static <T extends software.bernie.geckolib.animatable.GeoAnimatable> void renderDecals(GeoRenderer<T> renderer, BakedGeoModel baked, PoseStack poseStack,
                                        MultiBufferSource bufferSource, T animatable, float partialTick,
                                        int packedLight, UUID playerId, String transformer) {
        int[] lv = levels(playerId);
        int dents = 0;
        int burns = 0;
        for (int i = 0; i < 6; i++) {
            dents += lv[i];
            burns += lv[i + 6];
        }
        renderKind(renderer, baked, poseStack, bufferSource, animatable, partialTick, packedLight,
                transformer, "dents", dents);
        renderKind(renderer, baked, poseStack, bufferSource, animatable, partialTick, packedLight,
                transformer, "burns", burns);
    }

    private static <T extends software.bernie.geckolib.animatable.GeoAnimatable> void renderKind(GeoRenderer<T> renderer, BakedGeoModel baked, PoseStack poseStack,
                                       MultiBufferSource bufferSource, T animatable, float partialTick,
                                       int packedLight, String transformer, String kind, int total) {
        if (total <= 0) {
            return;
        }
        GeoModel<T> model = renderer.getGeoModel();
        for (int level = 1; level <= 3; level++) {
            int threshold = level == 1 ? 2 : (level == 2 ? 6 : 10);
            if (total < threshold) {
                break;
            }
            ResourceLocation texture = TransformersG1Mod.id(
                    "textures/entity/damage/" + transformer + "_" + kind + "_" + level + ".png");
            RenderType renderType = RenderType.entityTranslucent(texture);
            renderer.reRender(baked, poseStack, bufferSource, animatable, renderType, null,
                    partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        }
    }
}
