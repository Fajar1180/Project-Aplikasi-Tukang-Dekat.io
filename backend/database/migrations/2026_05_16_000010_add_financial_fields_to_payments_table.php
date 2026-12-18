<?php

use Illuminate\Database\Migrations\Migration;

return new class extends Migration
{
  /**
   * Run the migrations.
   * ponytail: redundant with 2026_05_16_000003 (which adds the same columns,
   * guarded, from repo B). Kept as no-op so the migrations table stays intact
   * on fresh + existing DBs. Add column-specific guards here if repo B's
   * financial schema ever diverges from 000003.
   */
  public function up(): void
  {
  }

  /**
   * Reverse the migrations.
   */
  public function down(): void
  {
  }
};
