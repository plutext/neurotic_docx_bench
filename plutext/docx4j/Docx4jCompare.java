import java.io.File;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.List;
import java.util.Map;
import org.docx4j.XmlUtils;
import org.docx4j.diff.Differencer;
import org.docx4j.openpackaging.packages.WordprocessingMLPackage;
import org.docx4j.openpackaging.parts.Part;
import org.docx4j.openpackaging.parts.WordprocessingML.BinaryPart;
import org.docx4j.openpackaging.parts.WordprocessingML.MainDocumentPart;
import org.docx4j.openpackaging.parts.relationships.Namespaces;
import org.docx4j.openpackaging.parts.relationships.RelationshipsPart;
import org.docx4j.openpackaging.parts.relationships.RelationshipsPart.AddPartBehaviour;
import org.docx4j.relationships.Relationship;
import org.docx4j.wml.Body;
import org.docx4j.wml.Document;

/** docx4j-compare <base.docx> <next.docx> <out.docx>: as docx4j-samples-docx-diffx CompareDocuments
 *  (base = older, next = newer; the redline is the newer package with the diffed body). */
public class Docx4jCompare {
    public static void main(String[] args) throws Exception {
        if (args.length != 3) { System.err.println("usage: docx4j-compare <base.docx> <next.docx> <out.docx>"); System.exit(2); }
        WordprocessingMLPackage newerPackage = WordprocessingMLPackage.load(new File(args[1]), org.docx4j.jaxb.McLoadMode.PRESERVE);
        WordprocessingMLPackage olderPackage = WordprocessingMLPackage.load(new File(args[0]), org.docx4j.jaxb.McLoadMode.PRESERVE);
        Body newerBody = ((Document) newerPackage.getMainDocumentPart().getJaxbElement()).getBody();
        Body olderBody = ((Document) olderPackage.getMainDocumentPart().getJaxbElement()).getBody();
        java.io.StringWriter sw = new java.io.StringWriter();
        javax.xml.transform.stream.StreamResult result = new javax.xml.transform.stream.StreamResult(sw);
        Calendar changeDate = null;
        Differencer pd = new Differencer();
        pd.setRelsDiffIdentifier("blagh");
        pd.diff(newerBody, olderBody, result, "someone", changeDate,
                newerPackage.getMainDocumentPart().getRelationshipsPart(),
                olderPackage.getMainDocumentPart().getRelationshipsPart());
        Body newBody = (Body) XmlUtils.unwrap(XmlUtils.unmarshalString(sw.toString()));
        ((Document) newerPackage.getMainDocumentPart().getJaxbElement()).setBody(newBody);
        handleRels(pd, newerPackage.getMainDocumentPart());
        File out = new File(args[2]);
        File tmp = new File(out.getPath() + ".part.docx");
        newerPackage.save(tmp);
        if (!tmp.renameTo(out)) throw new RuntimeException("could not rename " + tmp + " to " + out);
        System.exit(0);
    }

    private static void handleRels(Differencer pd, MainDocumentPart newMDP) throws Exception {
        RelationshipsPart rp = newMDP.getRelationshipsPart();
        List<Relationship> relsToRemove = new ArrayList<>();
        for (Relationship r : rp.getRelationships().getRelationship()) {
            if (r.getType().equals(Namespaces.IMAGE)) relsToRemove.add(r);
        }
        for (Relationship r : relsToRemove) rp.removeRelationship(r);
        Map<Relationship, Part> newRels = pd.getComposedRels();
        for (Relationship nr : newRels.keySet()) {
            if (nr.getTargetMode() != null && nr.getTargetMode().equals("External")) {
                newMDP.getRelationshipsPart().getRelationships().getRelationship().add(nr);
            } else {
                Part part = newRels.get(nr);
                if (part == null) {
                    System.err.println("ERROR! Couldn't find part for rel " + nr.getId() + "  " + nr.getTargetMode());
                } else {
                    if (part instanceof BinaryPart) ((BinaryPart) part).getBuffer();
                    newMDP.addTargetPart(part, AddPartBehaviour.RENAME_IF_NAME_EXISTS, nr.getId());
                }
            }
        }
    }
}
