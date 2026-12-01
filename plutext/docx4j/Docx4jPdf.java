import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import org.docx4j.Docx4J;
import org.docx4j.Docx4jProperties;
import org.docx4j.convert.out.FOSettings;
import org.docx4j.fonts.IdentityPlusMapper;
import org.docx4j.fonts.PhysicalFonts;
import org.docx4j.openpackaging.packages.WordprocessingMLPackage;

/** docx4j-pdf <in.docx> <out.pdf>: as docx4j-samples-docx-export-fo ConvertOutPDFviaXSLFO. */
public class Docx4jPdf {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) { System.err.println("usage: docx4j-pdf <in.docx> <out.pdf>"); System.exit(2); }
        Docx4jProperties.setProperty("docx4j.convert.out.fo.renderers.ConfiguredPDFDocumentHandler", true);
        PhysicalFonts.setRegex(null);
        WordprocessingMLPackage pkg = WordprocessingMLPackage.load(new File(args[0]));
        pkg.setFontMapper(new IdentityPlusMapper());
        FOSettings foSettings = new FOSettings(pkg);
        File out = new File(args[1]);
        File tmp = new File(out.getPath() + ".part");
        try (OutputStream os = new FileOutputStream(tmp)) {
            Docx4J.toFO(foSettings, os, Docx4J.FLAG_EXPORT_PREFER_NONXSL);
        }
        if (pkg.getMainDocumentPart().getFontTablePart() != null) {
            pkg.getMainDocumentPart().getFontTablePart().deleteEmbeddedFontTempFiles();
        }
        if (!tmp.renameTo(out)) throw new RuntimeException("could not rename " + tmp + " to " + out);
        System.exit(0);
    }
}
