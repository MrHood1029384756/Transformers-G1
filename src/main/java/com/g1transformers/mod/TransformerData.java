package com.g1transformers.mod;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

public record TransformerData(TransformerCharacter character, boolean isVehicle, int transformProgress,
                              boolean hasTrailer, int weaponMode, int weaponTimer, int combatMode) {
    public static final int COMBAT_NONE = 0;
    public static final int COMBAT_MELEE = 1;
    public static final int COMBAT_RANGED = 2;

    public static final TransformerData DEFAULT =
            new TransformerData(TransformerCharacter.NONE, false, 0, false, 0, 0, COMBAT_NONE);

    public static final Codec<TransformerData> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.STRING.fieldOf("character").forGetter(data -> data.character().animPrefix()),
            Codec.BOOL.optionalFieldOf("vehicle", false).forGetter(TransformerData::isVehicle),
            Codec.BOOL.optionalFieldOf("trailer", false).forGetter(TransformerData::hasTrailer)
    ).apply(instance, (name, vehicle, trailer) -> new TransformerData(
            TransformerCharacter.byName(name), vehicle, 0, trailer, 0, 0, COMBAT_NONE)));

    public TransformerData withCharacter(TransformerCharacter value) {
        return new TransformerData(value, value.isTransformer() && this.isVehicle, 0, false, 0, 0, COMBAT_NONE);
    }

    public TransformerData withVehicle(boolean value) {
        return new TransformerData(this.character, value, 24,
                value && this.hasTrailer && this.character == TransformerCharacter.OPTIMUS,
                this.weaponMode, this.weaponTimer, this.combatMode);
    }

    public TransformerData withTrailer(boolean value) {
        return new TransformerData(this.character, this.isVehicle, 24, value && !this.isVehicle
                ? this.hasTrailer : value, this.weaponMode, this.weaponTimer, this.combatMode);
    }

    public TransformerData withWeapon(int mode, int timer) {
        return new TransformerData(this.character, this.isVehicle, this.transformProgress,
                this.hasTrailer, mode, timer, this.combatMode);
    }

    public TransformerData withCombatMode(int mode) {
        return new TransformerData(this.character, this.isVehicle, this.transformProgress,
                this.hasTrailer, this.weaponMode, this.weaponTimer, mode);
    }

    public TransformerData tickProgress() {
        TransformerData step = this.transformProgress > 0
                ? new TransformerData(this.character, this.isVehicle, this.transformProgress - 1,
                        this.hasTrailer, this.weaponMode, this.weaponTimer, this.combatMode)
                : this;
        if (step.weaponTimer > 0) {
            step = new TransformerData(step.character, step.isVehicle, step.transformProgress,
                    step.hasTrailer, step.weaponMode, step.weaponTimer - 1, step.combatMode);
        }
        return step;
    }
}
