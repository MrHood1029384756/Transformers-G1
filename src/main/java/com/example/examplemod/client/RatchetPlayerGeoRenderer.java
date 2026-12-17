package com.example.examplemod.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.MultiBufferSource;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;

public final class RatchetPlayerGeoRenderer implements GeoRenderer<PlayerRatchetAnimatable> {
    private final RatchetPlayerModel model = new RatchetPlayerModel();

    @Override
    public GeoModel<PlayerRatchetAnimatable> getGeoModel() {
        return this.model;
    }

    @Override
    public PlayerRatchetAnimatable getAnimatable() {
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
    public void updateAnimatedTextureFrame(PlayerRatchetAnimatable animatable) {
    }

    public void render(BakedGeoModel baked, PoseStack poseStack, MultiBufferSource bufferSource,
                       PlayerRatchetAnimatable animatable, float partialTick, int packedLight) {
        RenderType renderType = this.model.getRenderType(animatable, this.model.getTextureResource(animatable));
        this.reRender(baked, poseStack, bufferSource, animatable, renderType, null,
                partialTick, packedLight, net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
    }
}
