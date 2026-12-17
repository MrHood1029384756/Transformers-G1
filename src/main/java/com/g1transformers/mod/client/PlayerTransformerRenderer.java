package com.g1transformers.mod.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;

public final class PlayerTransformerRenderer implements GeoRenderer<PlayerTransformerAnimatable> {
    private final PlayerTransformerModel model = new PlayerTransformerModel();

    @Override
    public GeoModel<PlayerTransformerAnimatable> getGeoModel() {
        return this.model;
    }

    @Override
    public PlayerTransformerAnimatable getAnimatable() {
        return null;
    }

    @Override
    public void fireCompileRenderLayersEvent() {
    }

    @Override
    public boolean firePreRenderEvent(PoseStack poseStack, BakedGeoModel model, MultiBufferSource bufferSource,
                                      float partialTick, int packedLight) {
        return true;
    }

    @Override
    public void firePostRenderEvent(PoseStack poseStack, BakedGeoModel model, MultiBufferSource bufferSource,
                                    float partialTick, int packedLight) {
    }

    @Override
    public void updateAnimatedTextureFrame(PlayerTransformerAnimatable animatable) {
    }

    public void render(BakedGeoModel baked, PoseStack poseStack, MultiBufferSource bufferSource,
                       PlayerTransformerAnimatable animatable, float partialTick, int packedLight) {
        RenderType renderType = this.model.getRenderType(animatable, this.model.getTextureResource(animatable));
        this.reRender(baked, poseStack, bufferSource, animatable, renderType, null,
                partialTick, packedLight, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
    }
}
