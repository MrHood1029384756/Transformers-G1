package com.example.examplemod.client;

import com.example.examplemod.EnergonCubeBlockEntity;
import com.example.examplemod.TransformersG1Mod;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.model.GeoModel;

public class EnergonCubeBlockGeoModel extends GeoModel<EnergonCubeBlockEntity> {
    @Override
    public ResourceLocation getModelResource(EnergonCubeBlockEntity animatable) {
        return animatable.getSips() > 0 || animatable.isProcessing()
                ? TransformersG1Mod.id("geo/energon_cube_full.geo.json")
                : TransformersG1Mod.id("geo/energon_cube_empty.geo.json");
    }

    @Override
    public ResourceLocation getTextureResource(EnergonCubeBlockEntity animatable) {
        return animatable.getSips() > 0 || animatable.isProcessing()
                ? TransformersG1Mod.id("textures/block/energon_cube_full.png")
                : TransformersG1Mod.id("textures/block/energon_cube_empty.png");
    }

    @Override
    public ResourceLocation getAnimationResource(EnergonCubeBlockEntity animatable) {
        return TransformersG1Mod.id("animations/energon_cube.animation.json");
    }

    @Override
    public RenderType getRenderType(EnergonCubeBlockEntity animatable, ResourceLocation texture) {
        return RenderType.entityTranslucent(texture);
    }

    @Override
    public void setCustomAnimations(EnergonCubeBlockEntity animatable, long instanceId,
                                    software.bernie.geckolib.animation.AnimationState<EnergonCubeBlockEntity> animationState) {
        GeoBone core = getAnimationProcessor().getBone("energon_core");
        if (core == null) {
            return;
        }
        float fill;
        if (animatable.getSips() > 0) {
            fill = animatable.getSips() / (float) EnergonCubeBlockEntity.MAX_SIPS;
        } else if (animatable.isProcessing()) {
            fill = animatable.progress();
        } else {
            fill = 0.0F;
        }
        float pulse = 1.0F + (float) Math.sin((animatable.getTick(0L) + animationState.getPartialTick()) * 0.12D) * 0.04F;
        core.setScaleX((0.25F + 0.75F * fill) * pulse);
        core.setScaleY(Math.max(0.08F, 0.25F + 0.75F * fill) * pulse);
        core.setScaleZ((0.25F + 0.75F * fill) * pulse);
        core.setPosY((fill - 0.6F) * 4.0F);
    }
}
