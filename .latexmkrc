$pdf_mode = 1;
$out_dir = 'build';
$aux_dir = "$out_dir/auxiliares";
$emulate_aux = 1;

# Las fuentes del manual y la captura compartida con el capítulo 3 viven en la aplicación.
my @aplicaciones = $ENV{BATCH_DOWNLOADER_ROOT}
    ? ($ENV{BATCH_DOWNLOADER_ROOT})
    : ('../Batch-Downloader', '../../Java/Batch-Downloader', 'Batch-Downloader');
my ($app) = grep { -f "$_/docs/tfg/manual_usuario.tex" } @aplicaciones;
# Si falta la aplicación, la compilación completa debe avisar aunque exista un PDF anterior.
$app //= $aplicaciones[0];
$app =~ tr|\\|/|;
my $manual = "$app/docs/tfg";
ensure_path('TEXINPUTS', "$manual/capturas");
@default_files = ('memoria.tex', 'anexos.tex', qq{"$manual/manual_usuario.tex"});

# Con SyncTeX, el editor abre el PDF de trabajo junto a los auxiliares.
# Solo se publican los tres documentos del TFG en la raíz de build/.
if (defined &add_hook) {
    $out2_dir = $out_dir;
    $out_dir = $aux_dir;
    add_hook('compile_begin', sub {
        my %doc = @_;
        @out2_exts = $doc{root_name} =~ /^(memoria|anexos|manual_usuario)$/ ? ('pdf') : ();
        return 0;
    });
}
