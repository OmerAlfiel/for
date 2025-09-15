# Simple SSL Certificate Generator
# University Assignment - Network Programming
# Student: Ahmed Ibrahim


from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import datetime
import ipaddress

def generate_certificates():
    """Generate simple SSL certificates for the chat server"""
    
    print("Creating SSL certificates...")
    
    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Certificate info
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, u"SD"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"Khartoum"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, u"Khartoum"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"University"),
        x509.NameAttribute(NameOID.COMMON_NAME, u"localhost"),
    ])
    
    # Create certificate
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        private_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.datetime.now(datetime.UTC)
    ).not_valid_after(
        datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=365)
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName(u"localhost"),
            x509.IPAddress(ipaddress.IPv4Address(u"127.0.0.1")),
        ]),
        critical=False,
    ).sign(private_key, hashes.SHA256())
    
    # Save private key
    with open("server-key.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Save certificate
    with open("server-cert.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    
    print("SSL certificates created successfully!")
    print("Files: server-cert.pem, server-key.pem")
    print("Note: These are for educational use only!")

if __name__ == "__main__":
    try:
        generate_certificates()
    except ImportError:
        print("Error: Need 'cryptography' library")
        print("Install with: pip install cryptography")
    except Exception as e:
        print(f"Error: {e}")
