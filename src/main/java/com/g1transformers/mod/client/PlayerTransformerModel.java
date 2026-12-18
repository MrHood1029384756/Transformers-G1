package com.g1transformers.mod.client;

import com.g1transformers.mod.G1TransformersMod;
import com.g1transformers.mod.TransformerCharacter;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class PlayerTransformerModel extends GeoModel<PlayerTransformerAnimatable> {
    public static final ResourceLocation GEO =
            G1TransformersMod.id("geo/player_transformer.geo.json");
    public static final ResourceLocation ALT_GEO =
            G1TransformersMod.id("geo/alt_parts.geo.json");
    public static final ResourceLocation TRAILER_GEO =
            G1TransformersMod.id("geo/optimus_trailer.geo.json");
    public static final ResourceLocation TRUCK_GEO =
            G1TransformersMod.id("geo/optimus_truck.geo.json");
    public static final ResourceLocation VAN_GEO =
            G1TransformersMod.id("geo/ratchet_van.geo.json");
    public static final ResourceLocation JET_GEO =
            G1TransformersMod.id("geo/starscream_jet.geo.json");
    public static final ResourceLocation ALT_TEXTURE =
            G1TransformersMod.id("textures/entity/alt_parts.png");
    public static final ResourceLocation TRUCK_TEXTURE =
            G1TransformersMod.id("textures/entity/optimus_truck.png");
    public static final ResourceLocation VAN_TEXTURE =
            G1TransformersMod.id("textures/entity/ratchet_van.png");
    public static final ResourceLocation JET_TEXTURE =
            G1TransformersMod.id("textures/entity/starscream_jet.png");
    public static final ResourceLocation TRAILER_TEXTURE =
            G1TransformersMod.id("textures/entity/optimus_trailer.png");
    public static final ResourceLocation ANIMATIONS =
            G1TransformersMod.id("animations/player_transformer.animation.json");

    public static ResourceLocation textureFor(TransformerCharacter character) {
        String prefix = character.isTransformer() ? character.animPrefix() : "optimus";
        return G1TransformersMod.id("textures/entity/" + prefix + ".png");
    }

    @Override
    public ResourceLocation getModelResource(PlayerTransformerAnimatable animatable) {
        return GEO;
    }

    @Override
    public ResourceLocation getTextureResource(PlayerTransformerAnimatable animatable) {
        return textureFor(TransformerCharacter.byIndex(animatable.characterIndex()));
    }

    @Override
    public ResourceLocation getAnimationResource(PlayerTransformerAnimatable animatable) {
        return ANIMATIONS;
    }

    @Override
    public RenderType getRenderType(PlayerTransformerAnimatable animatable, ResourceLocation texture) {
        return RenderType.entityTranslucent(texture);
    }
}
