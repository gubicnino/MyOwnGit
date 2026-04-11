
# A generic GitObject from which all objects inherit. This is an abstract class that defines the interface that all objects must implement.


class GitObject (object):

    def __init__(self, data=None):
        if data != None:
            self.deserialize(data)
        else:
            self.init()

    def serialize(self, repo):
        """This function MUST be implemented by subclasses.

        It must read the object's contents from self.data, a byte string, and
        do whatever it takes to convert it into a meaningful representation.
        What exactly that means depend on each subclass.

        """
        raise Exception("Unimplemented!")

    def deserialize(self, data):
        raise Exception("Unimplemented!")

    def init(self):
        pass
    
"""
    Blobs are user data, the content of every file you put in git (logo.png, README.md, main.py, ...)
    This makes them easy to manipulate, we just need to store and return their input unmodified.
"""
class GitBlob(GitObject):
    fmt=b'blob'

    def serialize(self):
        return self.blobdata

    def deserialize(self, data):
        self.blobdata = data
        
        
class GitCommit(GitObject):

    fmt=b'commit'

    def deserialize(self, data):
        from projectFiles.objects.objectManipulation import kvlm_parse
        self.kvlm = kvlm_parse(data)

    def serialize(self):
        from projectFiles.objects.objectManipulation import kvlm_serialize
        return kvlm_serialize(self.kvlm)

    def init(self):
        self.kvlm = dict()

class GitTree(GitObject):
    fmt=b'tree'

    def deserialize(self, data):
        from projectFiles.objects.objectManipulation import tree_parse
        self.items = tree_parse(data)

    def serialize(self):
        from projectFiles.objects.objectManipulation import tree_serialize
        return tree_serialize(self)

    def init(self):
        self.items = list()
        
# Can reuse the commit format, since tags are just commits with a different type and a few extra fields.
class GitTag(GitCommit):
    fmt = b'tag'