package com.g1transformers.mod;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

public record TransformerData(TransformerCharacter character, boolean isVehicle, int transformProgress) {
    public static final TransformerData DEFAULT = new TransformerData(TransformerCharacter.NONE, false, 0);

    public static final Codec<TransformerData> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.STRING.fieldOf("character").forGetter(data -> data.character().animPrefix()),
            Codec.BOOL.optionalFieldOf("vehicle", false).forGetter(TransformerData::isVehicle)
    ).apply(instance, (name, vehicle) -> new TransformerData(TransformerCharacter.byName(name), vehicle, 0)));

    public TransformerData withCharacter(TransformerCharacter value) {
        return new TransformerData(value, value.isTransformer() && this.isVehicle, 0);
    }

    public TransformerData withVehicle(boolean value) {
        return new TransformerData(this.character, value, 24);
    }

    public TransformerData tickProgress() {
        return this.transformProgress > 0 ? new TransformerData(this.character, this.isVehicle, this.transformProgress - 1) : this;
    }
}
